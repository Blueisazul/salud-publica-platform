import { createRouter, createWebHistory, type RouteRecordRaw } from "vue-router";
import DirectoryView from "../views/DirectoryView.vue";
import EstablishmentDetailView from "../views/EstablishmentDetailView.vue";

export const routes: RouteRecordRaw[] = [
  {
    path: "/",
    name: "directory",
    component: DirectoryView,
    meta: { title: "Directorio de Establecimientos — SANVIA" },
  },
  {
    path: "/directorio",
    redirect: { name: "directory" },
  },
  {
    path: "/directorio/:codIpress",
    name: "establishment-detail",
    component: EstablishmentDetailView,
    props: true,
    meta: { title: "Ficha de Establecimiento — SANVIA" },
  },
];

export function createSanviaRouter() {
  const router = createRouter({
    history: createWebHistory(),
    routes,
    scrollBehavior() {
      return { top: 0 };
    },
  });

  router.afterEach((to) => {
    const title = to.meta?.title;
    if (typeof title === "string" && typeof document !== "undefined") {
      document.title = title;
    }
  });

  return router;
}
