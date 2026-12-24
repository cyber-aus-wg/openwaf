using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// WIZ-09 (FR-006-09): activation waits for complete evidence, is sent once, and is never resubmitted when a reply is lost.
public sealed class VerificationViewModelTests
{
    private const string DraftId = "draft-0123456789abcdef0123456789abcdef";
    private const string Digest = "sha256:0000000000000000000000000000000000000000000000000000000000000001";
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static readonly string[] AllChecks = ["configuration", "connection", "allowed-request", "denial", "audit"];

    private static ValidationResult Result(params (string Id, CheckStatus Status)[] checks) => new(
        "1.0.0", DraftId, 2, Digest, "revision-a", "1.0.0", "trust-1", Now, Now.AddMinutes(10),
        [.. checks.Select(check => new ValidationCheck(check.Id, check.Status, []))]);

    private static ValidationResult AllPassed() => Result([.. AllChecks.Select(id => (id, CheckStatus.Passed))]);

    private static VerificationViewModel Model(IValidationClient? validation = null, IActivationClient? activation = null) =>
        new(new(DraftId, 2), validation ?? new FakeValidation(AllPassed()), activation ?? new FakeActivation(),
            () => "op-0123456789abcdef");

    private static string[] Enabled(VerificationViewModel model) =>
        [.. model.Actions.Where(action => action.Enabled).Select(action => action.Id).Order(StringComparer.Ordinal)];

    [Fact]
    public async Task ActivationIsRefusedWhileAnyCheckIsPending()
    {
        var activation = new FakeActivation();
        var model = Model(validation: new FakeValidation(Result(("configuration", CheckStatus.Passed))), activation: activation);

        Assert.False(model.CanActivate);
        await model.ActivateAsync();

        Assert.Equal(0, activation.Calls);
        Assert.Equal(CheckStatus.Pending, model.Checks.Single(check => check.Id == "audit").Status);
    }

    [Fact]
    public async Task AFailedCheckIsShownAndRetryRunsValidationAgainWithoutActivating()
    {
        var validation = new FakeValidation(
            Result([.. AllChecks.Select(id => (id, id == "denial" ? CheckStatus.Failed : CheckStatus.Passed))]),
            AllPassed());
        var activation = new FakeActivation();
        var model = Model(validation: validation, activation: activation);

        await model.RunValidationAsync();
        Assert.Equal(CheckStatus.Failed, model.Checks.Single(check => check.Id == "denial").Status);
        Assert.False(model.CanActivate);

        await model.RunValidationAsync();
        Assert.Equal(2, validation.Calls);
        Assert.True(model.CanActivate);
        Assert.Equal(0, activation.Calls);
    }

    [Fact]
    public async Task ADoubleClickStartsOneValidation()
    {
        var reply = new TaskCompletionSource<ValidationResult>();
        var validation = new FakeValidation(reply.Task);
        var model = Model(validation: validation);

        var first = model.RunValidationAsync();
        Assert.All(model.Checks, check => Assert.Equal(CheckStatus.Running, check.Status));
        var second = model.RunValidationAsync();
        reply.SetResult(AllPassed());
        await Task.WhenAll(first, second);

        Assert.Equal(1, validation.Calls);
    }

    [Fact]
    public async Task ALostValidationReplyIsInconclusiveAndIsNotSentAgain()
    {
        var validation = new FakeValidation(new TimeoutException("no reply"));
        var model = Model(validation: validation);

        await model.RunValidationAsync();

        Assert.All(model.Checks, check => Assert.Equal(CheckStatus.Inconclusive, check.Status));
        Assert.Equal("VALIDATION_UNKNOWN", Assert.Single(model.Errors).Code);
        Assert.Equal(1, validation.Calls);
        Assert.False(model.CanActivate);
    }

    [Fact]
    public async Task ASuccessfulActivationIsSentOnceAndReportedAsVerified()
    {
        var activation = new FakeActivation(Operation(ActivationPhase.Verified, RecoveryOutcome.None, "revision-b", null));
        var model = Model(activation: activation);
        await model.RunValidationAsync();

        await model.ActivateAsync();
        await model.ActivateAsync();

        Assert.Equal(1, activation.Calls);
        Assert.Equal("Applied and independently verified: revision revision-b.", model.Outcome);
        Assert.False(model.IsEnabled("activate"));
    }

    [Fact]
    public async Task AnAppliedRevisionWaitingForTrafficIsNotCalledVerified()
    {
        var activation = new FakeActivation(Operation(ActivationPhase.Applied, RecoveryOutcome.None, "revision-b", null));
        var model = Model(activation: activation);
        await model.RunValidationAsync();

        await model.ActivateAsync();

        Assert.Equal("Applied, not yet independently verified.", model.Outcome);
    }

    [Fact]
    public async Task ARolledBackActivationReportsTheEffectiveRevision()
    {
        var activation = new FakeActivation(Operation(ActivationPhase.Isolated, RecoveryOutcome.Restored, "revision-a", "HEALTH_FAILED"));
        var model = Model(activation: activation);
        await model.RunValidationAsync();

        await model.ActivateAsync();

        Assert.Equal("Restored the previous revision revision-a. The new revision was not kept.", model.Outcome);
        Assert.Equal("HEALTH_FAILED", Assert.Single(model.Errors).Code);
    }

    [Fact]
    public async Task ALostActivationReplyIsReconciledByOperationAndNeverResubmitted()
    {
        var activation = new FakeActivation(new TimeoutException("no reply"))
        {
            Lookup = Operation(ActivationPhase.Verified, RecoveryOutcome.None, "revision-b", null),
        };
        var model = Model(activation: activation);
        await model.RunValidationAsync();

        await model.ActivateAsync();
        Assert.Equal("INDETERMINATE", Assert.Single(model.Errors).Code);
        Assert.False(model.IsEnabled("activate"));

        await model.ReconcileAsync();

        Assert.Equal(1, activation.Calls);
        Assert.Equal(1, activation.Lookups);
        Assert.Equal("Applied and independently verified: revision revision-b.", model.Outcome);
    }

    [Fact]
    public async Task AnActivationAlreadyRequestedIsShownOnceAndNotOfferedAgain()
    {
        var activation = new FakeActivation(Operation(ActivationPhase.Requested, RecoveryOutcome.None, null, null));
        var model = Model(activation: activation);
        await model.RunValidationAsync();

        await model.ActivateAsync();

        Assert.Equal(1, activation.Calls);
        Assert.Equal("Activation already requested. Its result will appear here; it is not sent again.", model.Outcome);
        Assert.DoesNotContain(model.Actions, action => action.Id == "activate");

        await model.ActivateAsync();
        Assert.Equal(1, activation.Calls);
    }

    private static ActivationOperation Operation(ActivationPhase phase, RecoveryOutcome recovery, string? observed, string? error) =>
        new("1.0.0", "op-0123456789abcdef", DraftId, Digest, "admin-a", "revision-a", "revision-b", phase, recovery)
        {
            ObservedRevision = observed,
            ErrorCode = error,
        };

    private sealed class FakeValidation : IValidationClient
    {
        private readonly Queue<Func<Task<ValidationResult>>> replies = new();

        public FakeValidation(params ValidationResult[] answers)
        {
            foreach (var answer in answers)
            {
                replies.Enqueue(() => Task.FromResult(answer));
            }
        }

        public FakeValidation(Task<ValidationResult> reply) => replies.Enqueue(() => reply);

        public FakeValidation(Exception failure) => replies.Enqueue(() => Task.FromException<ValidationResult>(failure));

        public int Calls { get; private set; }

        public Task<ValidationResult> ValidateAsync(string draftId, int draftVersion, CancellationToken cancellation)
        {
            Calls++;
            return replies.Count > 0 ? replies.Dequeue()() : Task.FromResult(AllPassed());
        }
    }

    private sealed class FakeActivation : IActivationClient
    {
        private readonly Queue<Func<Task<ActivationOperation>>> replies = new();

        public FakeActivation(params ActivationOperation[] answers)
        {
            foreach (var answer in answers)
            {
                replies.Enqueue(() => Task.FromResult(answer));
            }
        }

        public FakeActivation(Exception failure) => replies.Enqueue(() => Task.FromException<ActivationOperation>(failure));

        public int Calls { get; private set; }

        public int Lookups { get; private set; }

        public ActivationOperation? Lookup { get; init; }

        public Task<ActivationOperation> ActivateAsync(string operationId, string draftId, string candidateDigest,
            string expectedRevision, CancellationToken cancellation)
        {
            Calls++;
            return replies.Count > 0 ? replies.Dequeue()() : Task.FromException<ActivationOperation>(new InvalidOperationException("unconfigured"));
        }

        public Task<ActivationOperation> OperationAsync(string operationId, CancellationToken cancellation)
        {
            Lookups++;
            return Task.FromResult(Lookup ?? throw new InvalidOperationException("no operation"));
        }
    }

    [Fact]
    public async Task AnOriginOutsideTheApprovedMatrixIsRefusedInPlainWords()
    {
        var activation = new FakeActivation(Operation(ActivationPhase.Refused, RecoveryOutcome.None, "revision-a", "ORIGIN_NOT_APPROVED"));
        var model = Model(activation: activation);
        await model.RunValidationAsync();

        await model.ActivateAsync();

        var issue = Assert.Single(model.Errors);
        Assert.Equal(("activation", "ORIGIN_NOT_APPROVED"), (issue.Field, issue.Code));
        Assert.Contains("approved network matrix", issue.Message);
        Assert.Contains("operator", issue.Message);
        Assert.Equal("Refused: the active revision is unchanged.", model.Outcome);
    }
}
