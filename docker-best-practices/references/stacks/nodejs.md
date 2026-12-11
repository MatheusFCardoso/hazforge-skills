# Node.js containers

Determine the Node line, package manager/version, workspace structure, lockfile, build script, runtime entrypoint, and native addon ABI. Compare Node Slim with Alpine using native-module and libc compatibility; do not select Alpine just for size.

## Dependencies and build

Use npm's lockfile installation, pnpm's supported frozen-lockfile mode, or Yarn's version-appropriate immutable/frozen behavior. Yarn Classic and modern Yarn have different commands and runtime layouts. Preserve workspaces, package-manager configuration, patch files, install hooks, and local packages required for resolution. Never mix lockfiles or install a different package manager merely for the container.

Example npm fragment; prerequisite: a single-package application using a committed package-lock.json, no source-dependent install hooks, and an existing `build` script:

```dockerfile
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . .
RUN npm run build
```

Build TypeScript and other generated code with build-time dependencies present. For runtime, perform a verified production-only install or prune compatible with the package manager. `NODE_ENV=production` is not by itself evidence that all development packages are absent. Keep native addons compiled for the runtime's Node ABI, architecture, and libc; do not copy host node_modules.

A verified runtime entrypoint can use exec form, for example `CMD ["node", "dist/server.js"]` only when that exact artifact exists and the application uses it. Preserve assets and migrations required at runtime. Use the image's existing non-root user when suitable and verify volume/write permissions. Signals must reach the Node process; do not assume a package-manager wrapper preserves shutdown behavior.

## Next.js

For configured standalone output, copy the traced `.next/standalone` output and required `.next/static` and `public` assets according to the project's layout. In monorepos verify tracing roots and actual server location. Standalone output is not a universal setting for static export or custom servers. Do not change Next.js configuration just to match an example without assessing behavior and authorization.

Set runtime host/port only from application evidence. Build-time public environment values become part of client assets; they cannot hold secrets and may require rebuilding to change. Native dependencies such as image processors need the same ABI review as other addons.

Sources: [Node image practices](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md), [npm ci](https://docs.npmjs.com/cli/commands/npm-ci), [pnpm Docker](https://pnpm.io/docker), [Yarn install](https://yarnpkg.com/cli/install), [Next.js standalone output](https://nextjs.org/docs/app/api-reference/config/next-config-js/output).
