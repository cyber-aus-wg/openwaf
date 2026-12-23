using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>The outcome of one connection test. A green result belongs only to the inputs it was run for.</summary>
public sealed record ConnectionCheck(bool Passed, string? Code);

/// <summary>
/// Tests one operator-approved destination. The real checker is the unprivileged helper (D4); tests use fakes.
/// </summary>
public interface IConnectionChecker
{
    Task<ConnectionCheck> CheckAsync(WebsiteSettings settings, CancellationToken cancellation);
}
