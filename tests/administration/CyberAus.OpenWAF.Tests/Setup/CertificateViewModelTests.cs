using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// WIZ-06 (FR-006-06): the certificate choice is explicit, pairs are checked, and failures can be retried safely.
public sealed class CertificateViewModelTests
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static CertificateContext Context(CertificateEvidence? evidence = null) =>
        new("www.example.com.au", Now, evidence);

    private static CertificateEvidence Good(DateTimeOffset? notAfter = null) =>
        new(["www.example.com.au"], notAfter ?? Now.AddDays(200), true, true);

    private static CertificateInput Acme(string challenge = "dns-01", string email = "ops@example.com.au") =>
        new(new() { Mode = CertificateMode.Acme, Challenge = challenge, Renewal = CertificateRenewal.Automatic }, email);

    private static string[] Enabled(CertificateViewModel model) =>
        [.. model.Actions.Where(action => action.Enabled).Select(action => action.Id).Order(StringComparer.Ordinal)];

    [Fact]
    public void ChangingTheMethodClearsTheOtherChoicesAndExpandsOnlyOneSection()
    {
        var model = new CertificateViewModel(Context(), new FakeIssuer(), new(new()
        {
            Mode = CertificateMode.Stored, Reference = "secret:trust/web01-cert",
        }, ""));

        model.SelectMode(CertificateMode.Acme);

        Assert.Equal(CertificateMode.Acme, model.ExpandedSection);
        Assert.Null(model.Input.Settings.Reference);
        Assert.Null(model.Input.Settings.Challenge);
        Assert.Equal(CertificateMode.Acme, model.Input.Settings.Mode);

        model.SelectMode(CertificateMode.Private);
        Assert.Null(model.Input.Settings.PrivateIssuer);
        Assert.Equal(CertificateMode.Private, model.ExpandedSection);
    }

    [Fact]
    public void AnHttpChallengeIsRefusedBecausePortEightyStaysClosed()
    {
        var model = new CertificateViewModel(Context(), new FakeIssuer(), Acme(challenge: null!));

        model.SetChallenge("http-01");

        var issue = Assert.Single(model.Errors);
        Assert.Equal(("certificate.challenge", "UNSUPPORTED_CHALLENGE"), (issue.Field, issue.Code));
        Assert.Contains("port 80", issue.Message);
        Assert.Null(model.Input.Settings.Challenge);

        model.SetChallenge("dns-01");
        Assert.Empty(model.Errors);
        Assert.Equal("dns-01", model.Input.Settings.Challenge);
    }

    [Fact]
    public void AutomaticIssuanceNeedsAContactAndPrerequisites()
    {
        var model = new CertificateViewModel(Context(), new FakeIssuer(), Acme(email: ""));

        Assert.Equal("CONTACT_REQUIRED", Assert.Single(model.Errors).Code);
        Assert.Equal(["checkPrerequisites"], Enabled(model));
        Assert.False(model.IsEnabled("request"));
    }

    [Fact]
    public void MismatchedNameKeyOrChainIsRefusedForAnImportedCertificate()
    {
        var wrongName = new CertificateEvidence(["other.example.com.au"], Now.AddDays(200), true, true);
        var wrongKey = new CertificateEvidence(["www.example.com.au"], Now.AddDays(200), false, true);
        var partialChain = new CertificateEvidence(["www.example.com.au"], Now.AddDays(200), true, false);

        AssertRefused(wrongName, "CERT_NAME_MISMATCH");
        AssertRefused(wrongKey, "KEY_MISMATCH");
        AssertRefused(partialChain, "CHAIN_INCOMPLETE");

        void AssertRefused(CertificateEvidence evidence, string code)
        {
            var model = new CertificateViewModel(Context(evidence), new FakeIssuer(),
                new(new() { Mode = CertificateMode.Import, Reference = "secret:trust/web01-cert" }, ""));

            Assert.Equal(code, Assert.Single(model.Errors).Code);
            Assert.False(model.Usable);
            Assert.DoesNotContain("use", model.Actions.Select(action => action.Id));
        }
    }

    [Fact]
    public void AnExpiringCertificateWarnsAndAnExpiredOneIsRefused()
    {
        var soon = new CertificateViewModel(Context(Good(Now.AddDays(10))), new FakeIssuer(),
            new(new() { Mode = CertificateMode.Stored, Reference = "secret:trust/web01-cert" }, ""));
        Assert.Equal("CERT_EXPIRES_SOON", Assert.Single(soon.Errors).Code);
        Assert.True(soon.Usable);

        var expired = new CertificateViewModel(Context(Good(Now.AddDays(-1))), new FakeIssuer(),
            new(new() { Mode = CertificateMode.Stored, Reference = "secret:trust/web01-cert" }, ""));
        Assert.Equal("CERT_EXPIRED", Assert.Single(expired.Errors).Code);
        Assert.False(expired.Usable);
    }

    [Fact]
    public async Task AFailedIssuanceCanBeRetriedAndACompletedOneIsNotRepeated()
    {
        var issuer = new FakeIssuer(
            new IssuanceReply(IssuanceStatus.Failed, null, "DNS_RECORD_MISSING"),
            new IssuanceReply(IssuanceStatus.Issued, "handle-1", null));
        var model = new CertificateViewModel(Context(), issuer, Acme());

        await model.RequestAsync();
        Assert.Equal(IssuanceState.Failed, model.Issuance);
        Assert.Equal("DNS_RECORD_MISSING", Assert.Single(model.Errors).Code);
        Assert.Equal(["retry"], Enabled(model).Where(id => id == "retry"));

        await model.RequestAsync();
        Assert.Equal(IssuanceState.Issued, model.Issuance);
        Assert.Equal(2, issuer.Requests);
        Assert.DoesNotContain("retry", Enabled(model));
    }

    [Fact]
    public async Task ADoubleClickWhilePendingSendsOneRequest()
    {
        var reply = new TaskCompletionSource<IssuanceReply>();
        var issuer = new FakeIssuer(reply.Task);
        var model = new CertificateViewModel(Context(), issuer, Acme());

        var first = model.RequestAsync();
        Assert.Equal(IssuanceState.Pending, model.Issuance);
        var second = model.RequestAsync();
        reply.SetResult(new(IssuanceStatus.Pending, "handle-1", null));
        await Task.WhenAll(first, second);

        Assert.Equal(1, issuer.Requests);
        Assert.False(model.IsEnabled("request"));
        Assert.True(model.IsEnabled("checkStatus"));
    }

    [Fact]
    public async Task ALostResponseLeavesTheStateUnknownAndIsNotResubmitted()
    {
        var issuer = new FakeIssuer(new TimeoutException("no reply"));
        var model = new CertificateViewModel(Context(), issuer, Acme());

        await model.RequestAsync();

        Assert.Equal(IssuanceState.Unknown, model.Issuance);
        Assert.Equal("ISSUANCE_UNKNOWN", Assert.Single(model.Errors).Code);
        Assert.True(model.IsEnabled("checkStatus"));
        Assert.False(model.IsEnabled("request"));
        Assert.Equal(1, issuer.Requests);
    }

    [Fact]
    public void TheCardNeverHoldsKeyMaterial()
    {
        var model = new CertificateViewModel(Context(), new FakeIssuer(), Acme());

        Assert.False(model.CanExposeKey);
    }

    private sealed class FakeIssuer : IIssuanceClient
    {
        private readonly Queue<Func<Task<IssuanceReply>>> replies = new();

        public FakeIssuer(params IssuanceReply[] answers)
        {
            foreach (var answer in answers)
            {
                replies.Enqueue(() => Task.FromResult(answer));
            }
        }

        public FakeIssuer(Task<IssuanceReply> reply) => replies.Enqueue(() => reply);

        public FakeIssuer(Exception failure) => replies.Enqueue(() => Task.FromException<IssuanceReply>(failure));

        public int Requests { get; private set; }

        public Task<IssuanceReply> RequestAsync(IssuanceRequest request, CancellationToken cancellation)
        {
            Requests++;
            return replies.Count > 0 ? replies.Dequeue()() : Task.FromResult(new IssuanceReply(IssuanceStatus.Failed, null, "UNCONFIGURED"));
        }

        public Task<IssuanceReply> StatusAsync(string handle, CancellationToken cancellation) =>
            Task.FromResult(new IssuanceReply(IssuanceStatus.Pending, handle, null));
    }
}
