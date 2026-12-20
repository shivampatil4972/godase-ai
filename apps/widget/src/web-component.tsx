import React from "react";
import { createRoot, type Root } from "react-dom/client";
import type { SupportedLanguage } from "@godase-ai/shared-types";
import widgetCss from "./styles/widget.css?inline";
import { WidgetApp } from "./WidgetApp";

class GodaseChatWidgetElement extends HTMLElement {
  private root: Root | null = null;
  private mountPoint: HTMLDivElement | null = null;

  static get observedAttributes() {
    return ["data-api-url", "data-company", "data-lang", "data-demo", "data-open"];
  }

  connectedCallback() {
    if (!this.shadowRoot) {
      // Hoist Tailwind v4 @property rules once into document.head because browsers
      // ignore @property declarations inside Shadow DOM stylesheets.
      if (typeof document !== "undefined" && !document.getElementById("godase-widget-tw-props")) {
        const propRules = widgetCss.match(/@property\s+--[^{]+\{[^}]*\}/g);
        if (propRules?.length) {
          const headStyle = document.createElement("style");
          headStyle.id = "godase-widget-tw-props";
          headStyle.textContent = propRules.join("\n");
          document.head.appendChild(headStyle);
        }
      }

      const shadow = this.attachShadow({ mode: "open" });
      const styleEl = document.createElement("style");
      styleEl.textContent = widgetCss;
      shadow.appendChild(styleEl);

      this.mountPoint = document.createElement("div");
      shadow.appendChild(this.mountPoint);
      this.root = createRoot(this.mountPoint);
    }
    this.renderWidget();
  }

  attributeChangedCallback() {
    this.renderWidget();
  }

  disconnectedCallback() {
    this.root?.unmount();
    this.root = null;
  }

  private renderWidget() {
    if (!this.root) return;
    const apiUrl =
      this.getAttribute("data-api-url") ||
      import.meta.env.VITE_DEFAULT_API_URL ||
      "http://localhost:8000/api/v1";
    const company = this.getAttribute("data-company") || "godase";
    const langAttr = (this.getAttribute("data-lang") || "en") as SupportedLanguage;
    const isDemo = this.getAttribute("data-demo") === "true";
    const defaultOpen = this.getAttribute("data-open") === "true";

    this.root.render(
      <React.StrictMode>
        <WidgetApp
          apiUrl={apiUrl}
          company={company}
          defaultLanguage={langAttr}
          isDemo={isDemo}
          defaultOpen={defaultOpen}
        />
      </React.StrictMode>
    );
  }
}

if (typeof customElements !== "undefined" && !customElements.get("godase-chat-widget")) {
  customElements.define("godase-chat-widget", GodaseChatWidgetElement);
}

// Auto-mount when included via <script src=".../widget.js" data-api-url="..." data-company="godase">
function autoMountFromScriptTag() {
  if (typeof document === "undefined") return;
  const currentScript = document.currentScript as HTMLScriptElement | null;
  const scripts = Array.from(document.querySelectorAll("script[data-api-url], script[src*='widget.js']"));
  const scriptEl = currentScript || scripts[scripts.length - 1] || null;
  if (!scriptEl) return;

  if (document.querySelector("godase-chat-widget")) return;

  const widgetEl = document.createElement("godase-chat-widget");
  const apiUrl = scriptEl.getAttribute("data-api-url");
  const company = scriptEl.getAttribute("data-company");
  const lang = scriptEl.getAttribute("data-lang");
  const demo = scriptEl.getAttribute("data-demo");
  const open = scriptEl.getAttribute("data-open");

  if (apiUrl) widgetEl.setAttribute("data-api-url", apiUrl);
  if (company) widgetEl.setAttribute("data-company", company);
  if (lang) widgetEl.setAttribute("data-lang", lang);
  if (demo) widgetEl.setAttribute("data-demo", demo);
  if (open) widgetEl.setAttribute("data-open", open);

  const attach = () => {
    if (!document.querySelector("godase-chat-widget")) {
      document.body.appendChild(widgetEl);
    }
  };
  if (document.body) {
    attach();
  } else {
    window.addEventListener("DOMContentLoaded", attach);
  }
}

autoMountFromScriptTag();

export { GodaseChatWidgetElement };
