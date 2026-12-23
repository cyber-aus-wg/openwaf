using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// WIZ-05 (FR-006-05): the internal server is reached only at approved addresses, and a result belongs to its inputs.
public sealed class WebsiteViewModelTests
{
    private static readonly IReadOnlyList<ApprovedOrigin> Approved =
        [new("web01.example.com.au", 443), new("web01.example.com.au", 8443), new("web01.example.com.au", 9443),
            new("192.0.2.50", 8443)];

    private static WebsiteInput Valid(string publicName = "www.example.com.au", string origin = "web01.example.com.au",
        string port = "443", string expected = "") => new(publicName, origin, port, expected);

    private static WebsiteViewModel Model(WebsiteInput? input = null, FakeChecker? checker = null,
        IReadOnlyList<ApprovedOrigin>? approved = null) =>
        new(new(approved ?? Approved), checker ?? new FakeChecker(), input ?? Valid());

    private static string[] Enabled(WebsiteViewModel model) =>
        [.. model.Actions.Where(action => action.Enabled).Select(action => action.Id).Order(StringComparer.Ordinal)];

    private static string[] Offered(WebsiteViewModel model) =>
        [.. model.Actions.Select(action => action.Id).Order(StringComparer.Ordinal)];

    [Fact]
    public void HostnameIsNormalisedAndAPastedOriginIsParsed()
    {
        var model = Model(Valid(publicName: "https://WWW.Example.com.au./"));

        Assert.Empty(model.Errors);
        Assert.Equal("www.example.com.au", model.PublicHostname);
        Assert.Equal("web01.example.com.au", model.OriginAddress);
        Assert.Equal(443, model.OriginPort);
        Assert.Equal("web01.example.com.au", model.ExpectedName);
    }

    [Fact]
    public void IpOriginWithoutExpectedNameIsRefusedAndAcceptedWithOne()
    {
        var refused = Model(Valid(origin: "192.0.2.50", port: "8443"));
        Assert.Equal("EXPECTED_NAME_REQUIRED", Assert.Single(refused.Errors).Code);
        Assert.Equal("website.expectedName", Assert.Single(refused.Errors).Field);
        Assert.False(refused.IsEnabled("test"));

        var accepted = Model(Valid(origin: "192.0.2.50", port: "8443", expected: "web01.example.com.au"));
        Assert.Empty(accepted.Errors);
        Assert.Equal(8443, accepted.OriginPort);
        Assert.Equal("web01.example.com.au", accepted.ExpectedName);
        Assert.True(accepted.IsEnabled("test"));
    }

    [Fact]
    public void CustomPortIsAcceptedAndAmbiguousOrOutOfRangePortsAreRefused()
    {
        var custom = Model(Valid(origin: "https://web01.example.com.au:8443", port: "8443"));
        Assert.Empty(custom.Errors);
        Assert.Equal(8443, custom.OriginPort);

        Assert.Equal("AMBIGUOUS_PORT", Assert.Single(Model(Valid(origin: "https://web01.example.com.au:8443", port: "9443")).Errors).Code);
        Assert.Equal("INVALID_PORT", Assert.Single(Model(Valid(port: "70000")).Errors).Code);
    }

    [Fact]
    public void CredentialsPathsAndPlainHttpAreRefusedWithoutEchoingTheSecret()
    {
        var credentials = Model(Valid(origin: "https://operator:hunter2@web01.example.com.au"));
        var issue = Assert.Single(credentials.Errors);
        Assert.Equal("CREDENTIALS_NOT_ALLOWED", issue.Code);
        Assert.DoesNotContain("hunter2", issue.Message);
        Assert.DoesNotContain("hunter2", string.Join(" ", credentials.Errors.Select(error => error.Message)));

        Assert.Equal("PATH_NOT_ALLOWED", Assert.Single(Model(Valid(origin: "https://web01.example.com.au/admin")).Errors).Code);
        Assert.Equal("SCHEME_NOT_HTTPS", Assert.Single(Model(Valid(origin: "http://web01.example.com.au")).Errors).Code);
    }

    [Fact]
    public void OriginOutsideTheApprovedMatrixIsRefusedWithAPlainExplanation()
    {
        var model = Model(Valid(origin: "other01.example.com.au"));

        Assert.Equal("ORIGIN_NOT_APPROVED", Assert.Single(model.Errors).Code);
        Assert.False(model.IsEnabled("test"));
        Assert.Contains("refused", model.MatrixNotice);
        Assert.Contains("operator", model.MatrixNotice);
        Assert.Contains("cannot add one", model.MatrixNotice);
    }

    [Fact]
    public async Task FailedCertificateNameOffersReviewAndRetestButNeverIgnoringErrors()
    {
        var checker = new FakeChecker(new ConnectionCheck(false, "CERT_NAME_MISMATCH"));
        var model = Model(checker: checker);

        await model.TestConnectionAsync();

        Assert.Equal(ConnectionState.Failed, model.Connection);
        Assert.Equal("CERT_NAME_MISMATCH", Assert.Single(model.Errors).Code);
        Assert.Equal("The server answered, but its certificate does not match. Check the server certificate name.",
            Assert.Single(model.Errors).Message);
        Assert.Equal(["retest", "reviewName", "technicalDetails"], Enabled(model));
        Assert.False(model.CanOfferIgnoreCertificateErrors);
        Assert.DoesNotContain(Offered(model), id => id.Contains("ignore", StringComparison.OrdinalIgnoreCase));
    }

    [Fact]
    public async Task RetestAfterTheNameIsCorrectedTurnsGreen()
    {
        var checker = new FakeChecker(new ConnectionCheck(false, "CERT_NAME_MISMATCH"), new ConnectionCheck(true, null));
        var model = Model(Valid(expected: "old01.example.com.au"), checker);
        await model.TestConnectionAsync();

        model.Edit(Valid(expected: "web01.example.com.au"));
        await model.TestConnectionAsync();

        Assert.Equal(ConnectionState.Verified, model.Connection);
        Assert.Empty(model.Errors);
        Assert.Equal(2, checker.Calls);
    }

    [Fact]
    public async Task ADelayedReplyAfterAnEditBelongsToTheOldInputsAndIsDiscarded()
    {
        var reply = new TaskCompletionSource<ConnectionCheck>();
        var checker = new FakeChecker(reply.Task);
        var model = Model(checker: checker);

        var pending = model.TestConnectionAsync();
        Assert.Equal(ConnectionState.Running, model.Connection);
        model.Edit(Valid(port: "9443", origin: "web01.example.com.au"));
        reply.SetResult(new ConnectionCheck(true, null));
        await pending;

        Assert.Equal(ConnectionState.NotTested, model.Connection);
        Assert.Empty(model.Errors);
        Assert.True(model.IsEnabled("test"));
    }

    private sealed class FakeChecker : IConnectionChecker
    {
        private readonly Queue<Task<ConnectionCheck>> replies = new();

        public FakeChecker(params ConnectionCheck[] answers)
        {
            foreach (var answer in answers)
            {
                replies.Enqueue(Task.FromResult(answer));
            }
        }

        public FakeChecker(Task<ConnectionCheck> reply) => replies.Enqueue(reply);

        public int Calls { get; private set; }

        public Task<ConnectionCheck> CheckAsync(WebsiteSettings settings, CancellationToken cancellation)
        {
            Calls++;
            return replies.Count > 0 ? replies.Dequeue() : Task.FromResult(new ConnectionCheck(false, "UNREACHABLE"));
        }
    }
}
