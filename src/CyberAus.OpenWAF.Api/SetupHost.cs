using System.Security.Cryptography;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;

namespace CyberAus.OpenWAF.Api;

/// <summary>Where the host finds its identity service and its folders.</summary>
public sealed record SetupHostSettings(Uri Portal, string InstallationId, Uri Identity, string StateFolder,
    string ActivationVolume, string AuditFolder);

/// <summary>
/// The private setup API as it runs (flow F2): the 003 session check in front of the routes, and the file stores,
/// the 001 activation volume and the 004 audit folder behind them.
/// </summary>
public static class SetupHost
{
    /// <summary>The application profile the gateway supports.</summary>
    private static readonly string[] ApplicationProfiles = ["generic-https"];

    public static WebApplication Build(SetupHostSettings settings, Func<DateTimeOffset> clock,
        HttpMessageHandler? identity, string url)
    {
        var builder = WebApplication.CreateSlimBuilder();
        builder.WebHost.UseUrls(url);
        builder.Logging.SetMinimumLevel(LogLevel.Warning);
        builder.Services.AddSingleton(_ => new ManagementSession(
            identity ?? new SocketsHttpHandler { AllowAutoRedirect = false, UseCookies = false, UseProxy = false },
            settings.Identity, settings.Portal, settings.InstallationId, clock, Key(settings.StateFolder)));
        var app = builder.Build();
        var session = app.Services.GetRequiredService<ManagementSession>();

        app.Use(async (context, next) =>
        {
            if (context.Request.Path.StartsWithSegments("/api"))
            {
                context.Response.Headers.CacheControl = "no-store";
                if (await session.AdmitAsync(context) is { } refusal)
                {
                    context.Response.StatusCode = refusal;
                    await context.Response.WriteAsJsonAsync(new
                    {
                        error = refusal switch
                        {
                            401 => "AUTHORITY_REQUIRED",
                            403 => "AUTHORITY_DENIED",
                            _ => "UNAVAILABLE",
                        },
                    });
                    return;
                }
            }
            await next(context);
        });

        var drafts = new SetupDraftStore(Path.Combine(settings.StateFolder, "drafts"), clock);
        var host = new FileActivationHost(settings.ActivationVolume);
        var activation = new SetupActivationService(drafts, host,
            new FileActivationOperations(Path.Combine(settings.StateFolder, "operations")),
            new FileDeploymentLock(settings.StateFolder), new FileActivationAudit(settings.AuditFolder),
            ApplicationProfiles, clock);
        app.MapGet("/healthz", () => Results.Ok());
        app.MapSetupApi(new SetupApiOptions(settings.Portal.GetLeftPart(UriPartial.Authority), session.Principal,
            session.TokenValid, drafts, activation)
        {
            Host = host,
            AntiForgeryToken = session.Token,
        });
        return app;
    }

    /// <summary>One random key per installation, kept with the drafts so a restart does not strand open pages.</summary>
    private static byte[] Key(string folder)
    {
        Directory.CreateDirectory(folder);
        var path = Path.Combine(folder, "anti-forgery.key");
        if (File.Exists(path) && File.ReadAllBytes(path) is { Length: 32 } existing)
        {
            return existing;
        }
        var key = RandomNumberGenerator.GetBytes(32);
        var options = new FileStreamOptions { Mode = FileMode.Create, Access = FileAccess.Write };
        if (!OperatingSystem.IsWindows())
        {
            options.UnixCreateMode = UnixFileMode.UserRead | UnixFileMode.UserWrite;
        }
        using var stream = new FileStream(path, options);
        stream.Write(key);
        return key;
    }
}
