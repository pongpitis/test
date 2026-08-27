import { Header } from "../components/header";
import { Hero } from "../components/hero";
import { About } from "../components/about";
import { Skills } from "../components/skills";
import { Projects } from "../components/projects";
import { Contact } from "../components/contact";
import { Footer } from "../components/footer";
import { Pet } from "../components/pet";
import { Notes } from "../components/notes";

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col bg-white dark:bg-black">
      <Header />
      <main className="flex-1">
        <Hero />
        <About />
        <Pet />
        <Notes />
        <Skills />
        <Projects />
        <Contact />
      </main>
      <Footer />
    </div>
  );
}
