using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

public enum IssuanceStatus { Pending, Issued, Failed }

public sealed record IssuanceRequest(string Hostname, string Challenge, string ContactEmail);

/// <summary>A scoped handle and a reason code. Never key material, never a request body.</summary>
public sealed record IssuanceReply(IssuanceStatus Status, string? Handle, string? Code);

/// <summary>The authorised provisioning service (F7). Tests use fakes; nothing here contacts an authority.</summary>
public interface IIssuanceClient
{
    Task<IssuanceReply> RequestAsync(IssuanceRequest request, CancellationToken cancellation);

    Task<IssuanceReply> StatusAsync(string handle, CancellationToken cancellation);
}
