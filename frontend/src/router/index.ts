import { createRouter, createWebHistory, type RouteRecordRaw } from "vue-router";
import DirectoryView from "../views/DirectoryView.vue";
import DocumentDetailView from "../views/DocumentDetailView.vue";
import EstablishmentDetailView from "../views/EstablishmentDetailView.vue";
import NormativeLibraryView from "../views/NormativeLibraryView.vue";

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
  {
    path: "/normativa",
    name: "normative-library",
    component: NormativeLibraryView,
    meta: { title: "Biblioteca Normativa Sanitaria — SANVIA" },
  },
  {
    path: "/normativa/:id",
    name: "document-detail",
    component: DocumentDetailView,
    props: true,
    meta: { title: "Ficha Documental — SANVIA" },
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
