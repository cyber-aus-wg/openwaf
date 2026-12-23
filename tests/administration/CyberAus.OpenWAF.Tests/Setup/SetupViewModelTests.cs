using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// FR-006-12 and WIZ-12: one authorised draft is sequenced through the eight cards, and every guard is in one place.
public sealed class SetupViewModelTests
{
    private static readonly SetupCard[] Everything =
    [
        SetupCard.Welcome, SetupCard.Administrator, SetupCard.Website, SetupCard.Certificate,
        SetupCard.Protection, SetupCard.Review, SetupCard.Verification, SetupCard.Completion,
    ];

    private static SetupViewModel AllGreen(string revision = "revision-a")
    {
        var model = new SetupViewModel(revision);
        foreach (var card in Everything)
        {
            model.MarkGreen(card, true);
        }
        return model;
    }

    [Fact]
    public void CompletionAndApplyNeedAllEightCardsGreen()
    {
        var model = new SetupViewModel("revision-a");
        foreach (var card in Everything.Take(7))
        {
            model.MarkGreen(card, true);
        }

        Assert.False(model.CanComplete);
        Assert.False(model.CanApply);

        model.MarkGreen(SetupCard.Completion, true);
        Assert.True(model.CanComplete);
        Assert.True(model.CanApply);
    }

    [Fact]
    public void AFailedCardIsNotGreenAndBlocksTheRest()
    {
        var model = AllGreen();

        model.MarkGreen(SetupCard.Certificate, false);

        Assert.False(model.IsGreen(SetupCard.Certificate));
        Assert.False(model.CanComplete);
    }

    [Fact]
    public void ACardOpensOnlyWhenEveryEarlierCardIsGreen()
    {
        var model = new SetupViewModel("revision-a");

        Assert.True(model.CanOpen(SetupCard.Welcome));
        Assert.False(model.CanOpen(SetupCard.Website));
        Assert.False(model.Navigate(SetupCard.Website));
        Assert.Equal(SetupCard.Welcome, model.Current);

        model.MarkGreen(SetupCard.Welcome, true);
        model.MarkGreen(SetupCard.Administrator, true);

        Assert.True(model.Navigate(SetupCard.Website));
        Assert.Equal(SetupCard.Website, model.Current);
    }

    [Fact]
    public void ARevisionChangeInvalidatesEveryResultBoundToTheOldRevision()
    {
        var model = AllGreen("revision-a");

        model.ActiveRevisionChanged("revision-b");

        Assert.Equal("revision-b", model.ActiveRevision);
        Assert.False(model.IsGreen(SetupCard.Review));
        Assert.False(model.IsGreen(SetupCard.Verification));
        Assert.False(model.IsGreen(SetupCard.Completion));
        Assert.False(model.CanApply);
        // Inputs that do not depend on the live revision keep their result.
        Assert.True(model.IsGreen(SetupCard.Welcome));
        Assert.True(model.IsGreen(SetupCard.Website));
        Assert.True(model.IsGreen(SetupCard.Certificate));
    }

    [Fact]
    public void EditFromReviewReturnsToReview()
    {
        var model = AllGreen();
        model.Navigate(SetupCard.Review);

        model.BeginEdit(SetupCard.Website);
        Assert.Equal(SetupCard.Website, model.Current);
        Assert.Equal(SetupCard.Review, model.EditReturn);

        Assert.True(model.FinishEdit());
        Assert.Equal(SetupCard.Review, model.Current);
        Assert.Null(model.EditReturn);
        Assert.False(model.FinishEdit());
    }

    [Fact]
    public void BackAndForwardReturnToTheSameCards()
    {
        var model = AllGreen();
        model.Navigate(SetupCard.Certificate);
        model.Navigate(SetupCard.Protection);

        Assert.True(model.Back());
        Assert.Equal(SetupCard.Certificate, model.Current);
        Assert.True(model.Forward());
        Assert.Equal(SetupCard.Protection, model.Current);
        Assert.False(model.Forward());
    }

    [Fact]
    public void ReloadResumesTheEarliestCardThatIsNotGreen()
    {
        var model = new SetupViewModel("revision-a");
        model.MarkGreen(SetupCard.Welcome, true);
        model.MarkGreen(SetupCard.Administrator, true);
        model.MarkGreen(SetupCard.Website, true);

        Assert.Equal(SetupCard.Certificate, model.Resume());
        Assert.Equal(SetupCard.Certificate, model.Current);
        Assert.False(model.Back());
    }

    [Fact]
    public void SignOutClearsSequenceResultsAndHistory()
    {
        var model = AllGreen();
        model.Navigate(SetupCard.Review);
        model.BeginEdit(SetupCard.Website);

        model.SignOut();

        Assert.True(model.SignedOut);
        Assert.Equal(SetupCard.Welcome, model.Current);
        Assert.Null(model.EditReturn);
        Assert.All(Everything, card => Assert.False(model.IsGreen(card)));
        Assert.False(model.CanComplete);
        Assert.False(model.Back());
    }

    [Fact]
    public void AnInterruptedApplyBlocksAnotherUntilItIsFinished()
    {
        var model = AllGreen();

        model.StartApply("op-apply-0001");
        Assert.Equal("op-apply-0001", model.PendingOperationId);
        Assert.False(model.CanApply);

        // The reply was lost: the pending operation is still the one to reconcile, not a new apply.
        Assert.False(model.CanApply);
        Assert.Equal("op-apply-0001", model.PendingOperationId);

        model.FinishApply();
        Assert.Null(model.PendingOperationId);
        Assert.True(model.CanApply);
    }
}
