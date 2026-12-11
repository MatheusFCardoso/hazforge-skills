# Frontend containers

Determine whether the application is static, server-rendered, or hybrid. React, Angular, Vue, and Vite do not imply one deployment model. Read the package scripts and framework configuration to determine the exact output directory, base URL, router strategy, and server requirements. For Next.js runtime packaging also use [Node.js](nodejs.md).

## Static artifact pipeline

Use a Node builder with the project's package manager and lockfile. Copy only the verified static output into a maintained web-server runtime, preferably a supported unprivileged Nginx or equivalent image. Do not ship node_modules, compilers, or source for a static-only site.

Example fragment; prerequisites: an existing `build` script, lockfile installation already completed, and verified output directory `dist`:

```dockerfile
RUN npm run build
# In the runtime stage, after selecting a verified unprivileged web image:
# COPY --from=build /app/dist/ /usr/share/nginx/html/
```

Angular output may include an additional browser directory; inspect it instead of assuming `dist`. Vue/Vite output is configurable. SSR needs a supported application server and runtime dependencies, not just a web server serving files.

## Server configuration

Verify the image's actual listen port and writable configuration/temp/PID paths before enabling non-root or read-only operation. Do not assume conventional privileged ports or that an image's entrypoint can rewrite read-only configuration.

For an established history-mode SPA router, an Nginx location fragment may be:

```nginx
location / {
    try_files $uri $uri/ /index.html;
}
```

Use this only when the application requires fallback. Keep API routes and missing static assets from accidentally returning HTML; verify subpath deployment and error behavior. Retain security headers, compression, and proxy/TLS conventions already owned by the ingress or web tier.

Cache content-hashed immutable assets for the intended retention period; keep the HTML entrypoint revalidatable so new releases can reference new assets. Do not cache user-specific or authenticated responses as public static content.

## Configuration boundaries

Public build-time environment variables are embedded into browser-delivered assets and are never secrets. Runtime environment changes do not automatically rewrite compiled JavaScript. Preserve the existing runtime configuration mechanism or obtain authorization for code/template changes; do not blindly substitute secrets into static files. Confirm required health paths and network exposure from the existing server configuration.

Sources: [Vite deployment](https://vite.dev/guide/static-deploy), [Angular deployment](https://angular.dev/tools/cli/deployment), [Vue deployment](https://vuejs.org/guide/best-practices/production-deployment.html), [React framework deployment](https://react.dev/learn/creating-a-react-app), [unprivileged Nginx](https://github.com/nginx/docker-nginx-unprivileged), [Nginx try_files](https://nginx.org/en/docs/http/ngx_http_core_module.html#try_files).
