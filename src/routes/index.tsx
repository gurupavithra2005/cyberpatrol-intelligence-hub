import { createFileRoute } from "@tanstack/react-router";

import { CyberPatrolDashboard } from "@/components/cyberpatrol-dashboard";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "CyberPatrol AI | Cyber Crime Wing" },
      {
        name: "description",
        content:
          "A local-first cybercrime intelligence and case-workspace shell for authorised Cyber Crime Wing analysts.",
      },
      { property: "og:title", content: "CyberPatrol AI | Cyber Crime Wing" },
      {
        property: "og:description",
        content: "Local-first cybercrime intelligence and case-workspace shell.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

function Index() {
  return <CyberPatrolDashboard />;
}
