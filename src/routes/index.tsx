import { createFileRoute, redirect } from "@tanstack/react-router";

export const Route = createFileRoute("/")({
  beforeLoad: async ({ context }) => {
    const user = await context.auth.restoreSession();
    throw redirect({ to: user === null ? "/auth" : "/dashboard" });
  },
  head: () => ({
    meta: [
      { title: "CyberPatrol AI | Cyber Crime Wing" },
      { name: "description", content: "A local-first cybercrime intelligence workspace for authorised analysts." },
      { property: "og:title", content: "CyberPatrol AI | Cyber Crime Wing" },
      { property: "og:description", content: "A local-first cybercrime intelligence workspace for authorised analysts." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
});
