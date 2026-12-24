# The private setup API (feature 006). Build from the repository root:
#   docker build -f deploy/setup/images/setup-api/Dockerfile .
FROM mcr.microsoft.com/dotnet/sdk@sha256:044eb0d119adb0b9f8a2a9ad039742d61aa70ff17a8e9d67648464250da0193e AS build
WORKDIR /source
COPY src/nuget.config src/Directory.Build.props src/
COPY src/CyberAus.OpenWAF/ src/CyberAus.OpenWAF/
COPY src/CyberAus.OpenWAF.Api/ src/CyberAus.OpenWAF.Api/
RUN dotnet restore src/CyberAus.OpenWAF.Api --locked-mode \
 && dotnet publish src/CyberAus.OpenWAF.Api --no-restore -c Release -p:UseAppHost=false -o /out \
 && mkdir -p /data/setup /data/audit

FROM mcr.microsoft.com/dotnet/aspnet@sha256:9dd98219c969bce690111b002347724bbcb903c4604ec3bd09b452ed640b816a
# Alpine packages of the base image that have corrected versions. Exact, so the build fails rather than drifts.
RUN apk add --no-cache --upgrade busybox=1.37.0-r35 busybox-binsh=1.37.0-r35 ssl_client=1.37.0-r35
WORKDIR /app
COPY --from=build /out/ ./
# A new named volume takes this ownership.
COPY --from=build --chown=8060:8060 /data/ /var/lib/openwaf/
USER 8060:8060
ENTRYPOINT ["dotnet", "CyberAus.OpenWAF.Api.dll"]
