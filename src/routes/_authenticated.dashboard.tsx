import { createFileRoute, redirect, useNavigate } from "@tanstack/react-router";

import { CyberPatrolDashboard } from "@/components/cyberpatrol-dashboard";

export const Route = createFileRoute("/_authenticated/dashboard")({
  head: () => ({
    meta: [
      { title: "Dashboard | CyberPatrol AI" },
      { name: "description", content: "A protected local cybercrime intelligence operations workspace." },
      { property: "og:title", content: "Dashboard | CyberPatrol AI" },
      { property: "og:description", content: "Review local services, records, and officer-controlled casework." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: DashboardPage,
});

function DashboardPage() {
  const auth = Route.useRouteContext().auth;
  const navigate = useNavigate({ from: "/dashboard" });

  async function signOut() {
    await auth.logout();
    await navigate({ to: "/auth" });
  }

  if (auth.user === null) throw redirect({ to: "/auth" });

  return <CyberPatrolDashboard accessToken={auth.token ?? ""} user={auth.user} onSignOut={signOut} />;
}
