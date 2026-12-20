import { createFileRoute, Outlet, redirect } from "@tanstack/react-router";

export const Route = createFileRoute("/_authenticated")({
  beforeLoad: async ({ context }) => {
    const user = await context.auth.restoreSession();
    if (user === null) throw redirect({ to: "/auth" });
    return { currentUser: user };
  },
  component: () => <Outlet />,
});
