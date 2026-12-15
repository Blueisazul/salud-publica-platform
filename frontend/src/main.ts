import { createApp } from "vue";
import "./styles/main.css";
import App from "./App.vue";
import { createSanviaRouter } from "./router";

const app = createApp(App);
app.use(createSanviaRouter());
app.mount("#app");
