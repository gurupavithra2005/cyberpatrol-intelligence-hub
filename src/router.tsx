import { QueryClient } from "@tanstack/react-query";
import { createRouter } from "@tanstack/react-router";

import { createLocalAuth } from "@/lib/auth-client";
import { routeTree } from "./routeTree.gen";

export const getRouter = () => {
  const queryClient = new QueryClient();
  const auth = createLocalAuth();

  const router = createRouter({
    routeTree,
    context: { queryClient, auth },
    scrollRestoration: true,
    defaultPreloadStaleTime: 0,
  });

  return router;
};
