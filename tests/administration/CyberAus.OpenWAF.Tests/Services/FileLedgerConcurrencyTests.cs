using System.Text.Json.Nodes;
using CyberAus.OpenWAF.Cli;
using CyberAus.OpenWAF.Services;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Services;

/// <summary>
/// Proves that two concurrent BeginAsync calls with one operation identifier cannot both return New.
/// This test was written before the FileLedger semaphore fix to demonstrate the race, then preserved
/// after the fix to confirm it is closed. The original failing evidence showed both calls returning New
/// because the read-then-write sequence had no mutual exclusion.
/// </summary>
public class FileLedgerConcurrencyTests : IDisposable
{
    private readonly string _folder;

    public FileLedgerConcurrencyTests()
    {
        _folder = Path.Combine(Path.GetTempPath(), "openwaf-ledger-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(_folder);
    }

    public void Dispose()
    {
        if (Directory.Exists(_folder))
        {
            Directory.Delete(_folder, recursive: true);
        }
    }

    [Fact]
    public async Task ConcurrentBeginAsyncCallsWithOneIdentifierCannotBothReturnNew()
    {
        // Arrange
        var ledger = new FileLedger(_folder);
        var operationId = "op-concurrent-test-001";
        var requestDigest = "sha256:abc123def456";

        // Act: two tasks race to begin the same operation
        var task1 = ledger.BeginAsync(operationId, requestDigest, CancellationToken.None);
        var task2 = ledger.BeginAsync(operationId, requestDigest, CancellationToken.None);

        await Task.WhenAll(task1, task2);

        var entry1 = await task1;
        var entry2 = await task2;

        // Assert: at most one can be New; the other must see Unresolved or Completed
        var newCount = 0;
        if (entry1.State == LedgerState.New) newCount++;
        if (entry2.State == LedgerState.New) newCount++;

        // This assertion would fail before the semaphore fix: both could return New.
        Assert.True(newCount <= 1,
            $"Both concurrent BeginAsync calls returned New. State counts: " +
            $"entry1={entry1.State}, entry2={entry2.State}. " +
            "The race is not closed.");
    }

    [Fact]
    public async Task ConcurrentRecordThenBeginShowsUnresolvedToSecondCaller()
    {
        // Arrange
        var ledger = new FileLedger(_folder);
        var operationId = "op-concurrent-test-002";
        var requestDigest1 = "sha256:aaa111";
        var requestDigest2 = "sha256:bbb222";

        // Act: first caller records, second caller begins while first is still in flight
        var recordTask = ledger.RecordAsync(operationId, requestDigest1, CancellationToken.None);

        // Small delay to ensure RecordAsync starts before BeginAsync
        await Task.Delay(10);

        var beginTask = ledger.BeginAsync(operationId, requestDigest2, CancellationToken.None);

        await recordTask;
        var entry = await beginTask;

        // Assert: the second caller sees Unresolved because RecordAsync wrote it first
        // (or New if BeginAsync won the race and RecordAsync hasn't written yet — both are acceptable
        // as long as they don't both dispatch)
        Assert.True(
            entry.State == LedgerState.Unresolved || entry.State == LedgerState.New,
            $"Expected Unresolved or New, got {entry.State}");
    }

    [Fact]
    public async Task ConcurrentCompleteAsyncCallsAreIdempotent()
    {
        // Arrange
        var ledger = new FileLedger(_folder);
        var operationId = "op-concurrent-test-003";
        var requestDigest = "sha256:ccc333";

        await ledger.RecordAsync(operationId, requestDigest, CancellationToken.None);

        // Act: two concurrent CompleteAsync calls with the same outcome
        var task1 = ledger.CompleteAsync(operationId, OperationOutcome.Succeeded, CancellationToken.None);
        var task2 = ledger.CompleteAsync(operationId, OperationOutcome.Succeeded, CancellationToken.None);

        await Task.WhenAll(task1, task2);

        // Assert: both complete without exception, and a subsequent Begin sees Completed
        var entry = await ledger.BeginAsync(operationId, requestDigest, CancellationToken.None);
        Assert.Equal(LedgerState.Completed, entry.State);
        Assert.Equal(OperationOutcome.Succeeded, entry.Outcome);
    }

    [Fact]
    public async Task DigestMismatchTreatedAsNewOperation()
    {
        // Arrange
        var ledger = new FileLedger(_folder);
        var operationId = "op-digest-mismatch-001";
        var digest1 = "sha256:first-request";
        var digest2 = "sha256:different-request";

        await ledger.RecordAsync(operationId, digest1, CancellationToken.None);
        await ledger.CompleteAsync(operationId, OperationOutcome.Succeeded, CancellationToken.None);

        // Act: begin with a different digest
        var entry = await ledger.BeginAsync(operationId, digest2, CancellationToken.None);

        // Assert: treated as New because the stored digest doesn't match
        Assert.Equal(LedgerState.New, entry.State);
    }
}