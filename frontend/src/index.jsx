import { lazy, Suspense, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { page } from "./client";
import { Footer, Navigation, PublicPage } from "./public";

const PrivatePage = lazy(() => import("./studio"));

function App() {
  const privateView = page.admin || page.screen === "preview";
  useEffect(() => {
    function restore(event) {
      if (event.persisted) location.reload();
    }
    window.addEventListener("pageshow", restore);
    if (location.hash && page.screen !== "auth") document.getElementById(location.hash.slice(1))?.scrollIntoView();
    return () => window.removeEventListener("pageshow", restore);
  }, []);
  return <>
    <a className="skip" href="#main">Skip to content</a>
    {privateView
      ? <Suspense fallback={<main className="wrap" role="status">Loading studio…</main>}><PrivatePage/></Suspense>
      : <><Navigation/><main id="main"><PublicPage/></main></>}
    <Footer/>
  </>;
}

createRoot(document.getElementById("root")).render(<App/>);
