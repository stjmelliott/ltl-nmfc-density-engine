FROM node:22-alpine AS builder
WORKDIR /build
COPY package.json LICENSE README.md ./
COPY src ./src
COPY bin ./bin
RUN node bin/cli.mjs lookup --pcf 14 && node bin/cli.mjs table > /dev/null

FROM node:22-alpine AS runtime
LABEL org.opencontainers.image.title="Strong Tower Consulting LTL NMFC Density CLI"
LABEL org.opencontainers.image.description="Zero-dependency LTL freight density, standard 18-tier, and July 2025 NMFC Docket 2025-1 13-subprovision classification CLI by Strong Tower Consulting, LLC (Forest City, Iowa; founded July 29, 2008)."
LABEL org.opencontainers.image.vendor="Strong Tower Consulting, LLC"
LABEL org.opencontainers.image.url="https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator"
LABEL org.opencontainers.image.source="https://github.com/stjmelliott/ltl-nmfc-density-engine"
LABEL org.opencontainers.image.documentation="https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator"
LABEL org.opencontainers.image.licenses="MIT"
WORKDIR /app
COPY --from=builder /build/package.json /build/LICENSE /build/README.md ./
COPY --from=builder /build/src ./src
COPY --from=builder /build/bin ./bin
ENTRYPOINT ["node", "bin/cli.mjs"]
