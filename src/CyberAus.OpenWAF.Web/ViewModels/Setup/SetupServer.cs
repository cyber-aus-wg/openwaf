using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

public enum SetupAvailability { Ready, SessionEnded, Unavailable }

/// <summary>What the server publishes for this principal. Names only: no reference or key material.</summary>
public sealed record SetupEnvironment(
    string? ActiveRevision,
    IReadOnlyList<ApprovedOrigin>? Origins,
    IReadOnlyList<ProtectionPolicy> Policies,
    IReadOnlyList<string> ConfiguredHostnames)
{
    public static readonly SetupEnvironment Unknown = new(null, null, [], []);
}

/// <summary>The server's state read on entry. The draft is the caller's own, already authorised by the server.</summary>
public sealed record SetupSnapshot(
    SetupAvailability Availability,
    AdministratorContext? Administrator,
    SetupDraft? Draft,
    ActivationOperation? Operation,
    SetupEnvironment Environment)
{
    public static SetupSnapshot Lost(SetupAvailability availability) =>
        new(availability, null, null, null, SetupEnvironment.Unknown);
}

/// <summary>Everything the wizard asks of the management service. Each call is judged by the server.</summary>
public interface ISetupServer : IDraftClient, IConnectionChecker, IIssuanceClient, IValidationClient, IActivationClient
{
    /// <summary>Raised when a later call finds the session ended or the service gone.</summary>
    event Action<SetupAvailability>? Lost;

    Task<SetupSnapshot> LoadAsync(string? operationId, CancellationToken cancellation);

    Task<DraftResponse> CreateAsync(SetupInputs inputs, CancellationToken cancellation);

    Task<DraftResponse> DiscardAsync(string draftId, int expectedVersion, CancellationToken cancellation);
}

/// <summary>A step this appliance cannot perform yet. Nothing was sent.</summary>
public sealed class SetupUnavailableException(string code) : Exception(code);
