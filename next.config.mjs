// BASE_PATH ustawia się przy eksporcie statycznym na GitHub Pages (np. /predyktor).
const base = process.env.BASE_PATH || "";
const nextConfig = { devIndicators: false, basePath: base, env: { NEXT_PUBLIC_BASE_PATH: base } };
export default nextConfig;
