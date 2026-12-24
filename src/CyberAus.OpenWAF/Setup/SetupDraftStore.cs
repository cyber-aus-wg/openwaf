using System.Runtime.Versioning;
using System.Security.Cryptography;
using System.Text;

namespace CyberAus.OpenWAF;

/// <summary>Who is asking, as the server established it. Never built from anything the client sent.</summary>
public sealed record SetupPrincipal(
    string Subject, string InstallationId, bool IsAdministrator, DateTimeOffset GrantExpiresAt);

public enum DraftOutcome { Ok, Denied, NotFound, Conflict, Invalid, Unavailable }

public sealed record DraftResponse(DraftOutcome Outcome, SetupDraft? Draft, IReadOnlyList<FieldIssue> Issues);

/// <summary>What the server observes to be live. The client never supplies it.</summary>
public sealed record ActiveSnapshot(string Revision, SiteConfiguration? Configuration);

public sealed record RebaseResponse(
    DraftOutcome Outcome, SetupDraft? Draft, SetupSummary? Report, IReadOnlyList<FieldIssue> Issues);

/// <summary>
/// Drafts in one server folder, one file each, replaced atomically under a per-draft lock. Every call
/// checks the principal. Nothing here reads or writes active configuration, and no method publishes.
/// </summary>
[UnsupportedOSPlatform("browser")]
public sealed class SetupDraftStore(string folder, Func<DateTimeOffset> clock, Action? beforeCommit = null)
{
    private static readonly TimeSpan LockWait = TimeSpan.FromSeconds(5);

    public DraftResponse Create(SetupPrincipal principal, string siteId, string expectedActiveRevision, SetupInputs inputs)
    {
        if (!HasAuthority(principal))
        {
            return Refused(DraftOutcome.Denied);
        }
        var draft = new SetupDraft(SetupJson.SchemaVersion, "draft-" + RandomNumberGenerator.GetHexString(32, true),
            principal.InstallationId, siteId, principal.Subject, expectedActiveRevision, 1,
            SetupRules.FindLastStep(inputs),
            SetupRules.ComputeContentDigest(siteId, expectedActiveRevision, inputs), inputs);
        Directory.CreateDirectory(folder);
        return Commit(draft);
    }

    public DraftResponse Read(SetupPrincipal principal, string draftId)
    {
        if (!HasAuthority(principal))
        {
            return Refused(DraftOutcome.Denied);
        }
        // The pattern also keeps the identifier from naming anything outside the folder.
        if (!SetupRules.DraftIdentifier().IsMatch(draftId) || !File.Exists(PathOf(draftId)))
        {
            return Refused(DraftOutcome.NotFound);
        }
        var stored = SetupRules.ReadDraft(File.ReadAllText(PathOf(draftId)));
        if (stored.Value is not { } draft || draft.DraftId != draftId)
        {
            return new(DraftOutcome.Unavailable, null, stored.Issues);
        }
        return draft.OwnerScope == principal.Subject && draft.InstallationId == principal.InstallationId
            ? new(DraftOutcome.Ok, draft, [])
            : Refused(DraftOutcome.Denied);
    }

    /// <summary>The caller's most recently written draft, or none. Another owner's draft is never returned.</summary>
    public DraftResponse FindLatest(SetupPrincipal principal)
    {
        if (!HasAuthority(principal))
        {
            return Refused(DraftOutcome.Denied);
        }
        if (!Directory.Exists(folder))
        {
            return Refused(DraftOutcome.NotFound);
        }
        foreach (var file in new DirectoryInfo(folder).GetFiles("draft-*.json").OrderByDescending(item => item.LastWriteTimeUtc))
        {
            var found = Read(principal, Path.GetFileNameWithoutExtension(file.Name));
            if (found.Outcome == DraftOutcome.Ok)
            {
                return found;
            }
        }
        return Refused(DraftOutcome.NotFound);
    }

    /// <summary>Removes the draft, and nothing else, only at the version the caller last saw.</summary>
    public DraftResponse Discard(SetupPrincipal principal, string draftId, int expectedVersion)
    {
        var current = Read(principal, draftId);
        if (current.Outcome != DraftOutcome.Ok)
        {
            return current;
        }
        using var held = Lock(draftId);
        if (held is null)
        {
            return Refused(DraftOutcome.Unavailable);
        }
        current = Read(principal, draftId);
        if (current.Draft is not { } draft)
        {
            return current;
        }
        if (draft.DraftVersion != expectedVersion)
        {
            return current with { Outcome = DraftOutcome.Conflict };
        }
        File.Delete(PathOf(draftId));
        return new(DraftOutcome.Ok, null, []);
    }

    /// <summary>Saves only over the version the editor last saw; otherwise returns the newer draft.</summary>
    public DraftResponse Save(SetupPrincipal principal, string draftId, int expectedVersion, SetupInputs inputs)
    {
        var current = Read(principal, draftId);
        if (current.Outcome != DraftOutcome.Ok)
        {
            return current;
        }
        using var held = Lock(draftId);
        if (held is null)
        {
            return Refused(DraftOutcome.Unavailable);
        }
        // Read again under the lock: another writer may have committed since.
        current = Read(principal, draftId);
        if (current.Draft is not { } draft)
        {
            return current;
        }
        if (draft.DraftVersion != expectedVersion)
        {
            return current with { Outcome = DraftOutcome.Conflict };
        }
        return Commit(draft with
        {
            DraftVersion = draft.DraftVersion + 1,
            Inputs = inputs,
            LastValidStep = SetupRules.FindLastStep(inputs),
            ContentDigest = SetupRules.ComputeContentDigest(draft.SiteId, draft.ExpectedActiveRevision, inputs),
        });
    }

    /// <summary>
    /// The only way a draft moves to another active revision. The new draft version makes every earlier
    /// validation result inapplicable, and the report shows what the draft would now change.
    /// </summary>
    public RebaseResponse Rebase(SetupPrincipal principal, string draftId, int expectedVersion, ActiveSnapshot active)
    {
        var current = Read(principal, draftId);
        if (current.Outcome != DraftOutcome.Ok)
        {
            return new(current.Outcome, null, null, current.Issues);
        }
        using var held = Lock(draftId);
        if (held is null)
        {
            return new(DraftOutcome.Unavailable, null, null, []);
        }
        current = Read(principal, draftId);
        if (current.Draft is not { } draft)
        {
            return new(current.Outcome, null, null, current.Issues);
        }
        if (draft.DraftVersion != expectedVersion)
        {
            return new(DraftOutcome.Conflict, draft, null, []);
        }
        // Without the live values there are no differences to show, so the draft stays where it is.
        var problem = active.Configuration is null
            ? active.Revision == "none" ? null : "ACTIVE_UNKNOWN"
            : active.Configuration.Revision != active.Revision
              || SetupRules.CheckSite(active.Configuration, new()).Any() ? "ACTIVE_INCONSISTENT" : null;
        if (problem is not null)
        {
            return new(DraftOutcome.Unavailable, draft, null, [new("expectedActiveRevision", problem)]);
        }
        if (draft.ExpectedActiveRevision == active.Revision)
        {
            return new(DraftOutcome.Invalid, draft, null, [new("expectedActiveRevision", "NOT_STALE")]);
        }
        var saved = Commit(draft with
        {
            DraftVersion = draft.DraftVersion + 1,
            ExpectedActiveRevision = active.Revision,
            ContentDigest = SetupRules.ComputeContentDigest(draft.SiteId, active.Revision, draft.Inputs),
        });
        if (saved.Draft is not { } moved)
        {
            return new(saved.Outcome, draft, null, saved.Issues);
        }
        var report = new SetupSummary(SetupJson.SchemaVersion, moved.DraftId, moved.DraftVersion,
            [
                new("expectedActiveRevision", draft.ExpectedActiveRevision, active.Revision, Masked: false),
                .. SetupProjection.Compare(moved, active.Configuration?.Sites.SingleOrDefault(site => site.Id == moved.SiteId)),
            ],
            [], [], ["Verify the configuration again"]);
        return new(DraftOutcome.Ok, moved, report, []);
    }

    private bool HasAuthority(SetupPrincipal principal) =>
        principal.IsAdministrator && principal.GrantExpiresAt > clock();

    private static DraftResponse Refused(DraftOutcome outcome) => new(outcome, null, []);

    private string PathOf(string draftId) => Path.Combine(folder, draftId + ".json");

    private FileStream? Lock(string draftId)
    {
        var path = Path.Combine(folder, draftId + ".lock");
        var deadline = Environment.TickCount64 + (long)LockWait.TotalMilliseconds;
        while (true)
        {
            try
            {
                return new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
            }
            catch (IOException) when (Environment.TickCount64 < deadline)
            {
                Thread.Sleep(10);
            }
            catch (IOException)
            {
                return null;
            }
        }
    }

    /// <summary>Holds the draft to the full reading rules, then swaps the file in one rename.</summary>
    private DraftResponse Commit(SetupDraft draft)
    {
        List<FieldIssue> refused = [.. SetupRules.CheckOffered(draft.Inputs)];
        if (refused.Count > 0)
        {
            return new(DraftOutcome.Invalid, null, refused);
        }
        var json = SetupJson.Write(draft);
        var checkedDraft = SetupRules.ReadDraft(json);
        if (checkedDraft.Value is null)
        {
            return new(DraftOutcome.Invalid, null, checkedDraft.Issues);
        }
        var temporary = Path.Combine(folder, $".{draft.DraftId}.{RandomNumberGenerator.GetHexString(8, true)}.tmp");
        try
        {
            using (var stream = new FileStream(temporary, FileMode.CreateNew, FileAccess.Write))
            {
                stream.Write(Encoding.UTF8.GetBytes(json));
                stream.Flush(flushToDisk: true);
            }
            beforeCommit?.Invoke();
            File.Move(temporary, PathOf(draft.DraftId), overwrite: true);
        }
        finally
        {
            File.Delete(temporary);
        }
        return new(DraftOutcome.Ok, draft, []);
    }
}
