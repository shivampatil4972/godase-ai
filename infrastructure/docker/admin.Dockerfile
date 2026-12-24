FROM node:22-alpine AS builder
WORKDIR /workspace

COPY package.json /workspace/package.json
COPY packages/shared-types /workspace/packages/shared-types
COPY apps/admin /workspace/apps/admin

RUN npm install --workspace=@godase-ai/admin --include-workspace-root
ARG NEXT_PUBLIC_API_URL=/api/v1
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
RUN npm --workspace=@godase-ai/admin run build

FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup --system nextjs && adduser --system --ingroup nextjs nextjs

COPY --from=builder --chown=nextjs:nextjs /workspace/apps/admin/.next/standalone ./
COPY --from=builder --chown=nextjs:nextjs /workspace/apps/admin/.next/static ./apps/admin/.next/static
COPY --from=builder --chown=nextjs:nextjs /workspace/apps/admin/public ./apps/admin/public

USER nextjs
EXPOSE 3000
CMD ["node", "apps/admin/server.js"]
