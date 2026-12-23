namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

// FR-006-12 (WIZ-12): sequences the eight cards from one authorised draft. Every guard lives here.

public enum SetupCard { Welcome, Administrator, Website, Certificate, Protection, Review, Verification, Completion }

public sealed class SetupViewModel(string activeRevision)
{
    /// <summary>The order in which a site is set up. A card opens only when every earlier card is green.</summary>
    public static readonly IReadOnlyList<SetupCard> Order =
    [
        SetupCard.Welcome, SetupCard.Administrator, SetupCard.Website, SetupCard.Certificate,
        SetupCard.Protection, SetupCard.Review, SetupCard.Verification, SetupCard.Completion,
    ];

    /// <summary>The cards whose result is bound to the live revision: a new revision makes them stale.</summary>
    private static readonly SetupCard[] RevisionBound = [SetupCard.Review, SetupCard.Verification, SetupCard.Completion];

    private readonly HashSet<SetupCard> green = [];
    private readonly Stack<SetupCard> back = new();
    private readonly Stack<SetupCard> forward = new();

    public SetupCard Current { get; private set; } = SetupCard.Welcome;

    public SetupCard? EditReturn { get; private set; }

    public bool SignedOut { get; private set; }

    public string? ActiveRevision { get; private set; } = activeRevision;

    public string? PendingOperationId { get; private set; }

    public bool IsGreen(SetupCard card) => green.Contains(card);

    public bool CanComplete => Order.All(IsGreen);

    public bool CanApply => CanComplete && PendingOperationId is null && !SignedOut;

    public bool CanOpen(SetupCard card)
    {
        var position = Order.ToList().IndexOf(card);
        return Order.Take(position).All(IsGreen);
    }

    /// <summary>Records one card's individual result. A failed result is never green.</summary>
    public void MarkGreen(SetupCard card, bool passed)
    {
        if (passed)
        {
            green.Add(card);
        }
        else
        {
            green.Remove(card);
        }
    }

    public bool Navigate(SetupCard card)
    {
        if (card == Current)
        {
            return true;
        }
        if (!CanOpen(card))
        {
            return false;
        }
        back.Push(Current);
        forward.Clear();
        Current = card;
        return true;
    }

    public bool Back()
    {
        if (back.Count == 0)
        {
            return false;
        }
        forward.Push(Current);
        Current = back.Pop();
        return true;
    }

    public bool Forward()
    {
        if (forward.Count == 0)
        {
            return false;
        }
        back.Push(Current);
        Current = forward.Pop();
        return true;
    }

    /// <summary>An edit opens a card from Review and returns there. It adds no history entry of its own.</summary>
    public void BeginEdit(SetupCard card)
    {
        EditReturn = Current;
        Current = card;
    }

    public bool FinishEdit()
    {
        if (EditReturn is not { } returnTo)
        {
            return false;
        }
        Current = returnTo;
        EditReturn = null;
        return true;
    }

    public void ActiveRevisionChanged(string revision)
    {
        if (revision == ActiveRevision)
        {
            return;
        }
        ActiveRevision = revision;
        foreach (var card in RevisionBound)
        {
            green.Remove(card);
        }
    }

    /// <summary>Forgets the draft view, results and history. The draft itself stays on the server.</summary>
    public void SignOut()
    {
        SignedOut = true;
        green.Clear();
        back.Clear();
        forward.Clear();
        EditReturn = null;
        PendingOperationId = null;
        Current = SetupCard.Welcome;
    }

    /// <summary>Only one apply may be pending. A lost reply leaves it pending until it is reconciled.</summary>
    public void StartApply(string operationId)
    {
        if (CanApply)
        {
            PendingOperationId = operationId;
        }
    }

    public void FinishApply() => PendingOperationId = null;

    /// <summary>Resumes at the earliest card that is not green, with no history to step back through.</summary>
    public SetupCard Resume()
    {
        var card = Order.FirstOrDefault(item => !IsGreen(item), SetupCard.Completion);
        Current = card;
        back.Clear();
        forward.Clear();
        return card;
    }
}
