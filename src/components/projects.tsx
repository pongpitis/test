"use client";

const projects = [
  {
    title: "E-Commerce Platform",
    description:
      "A full-featured online store with product catalog, shopping cart, and secure checkout. Built with Next.js, Stripe, and PostgreSQL.",
    tags: ["Next.js", "TypeScript", "Stripe", "PostgreSQL"],
    image: "/project1.jpg",
    demoUrl: "#",
    repoUrl: "#",
  },
  {
    title: "Task Management App",
    description:
      "A collaborative task management tool with real-time updates, team collaboration, and file sharing. Features drag-and-drop interface.",
    tags: ["React", "Node.js", "Socket.io", "MongoDB"],
    image: "/project2.jpg",
    demoUrl: "#",
    repoUrl: "#",
  },
  {
    title: "Social Media Dashboard",
    description:
      "Analytics dashboard for social media managers with insights, scheduling, and content creation tools. Real-time data visualization.",
    tags: ["Next.js", "Tailwind", "Recharts", "Prisma"],
    image: "/project3.jpg",
    demoUrl: "#",
    repoUrl: "#",
  },
];

export function Projects() {
  return (
    <section id="projects" className="py-20 sm:py-32 bg-gray-50 dark:bg-zinc-900/50">
      <div className="container mx-auto px-4">
        <div className="mb-16 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl dark:text-white">
            Featured Projects
          </h2>
          <p className="max-w-2xl mx-auto text-lg text-gray-600 dark:text-gray-300">
            Some of my recent work demonstrating my skills and experience
          </p>
        </div>

        <div className="grid gap-12 md:grid-cols-2 lg:grid-cols-3">
          {projects.map((project, index) => (
            <article
              key={index}
              className="hover-lift animate-fade-up group flex flex-col overflow-hidden rounded-2xl border border-transparent bg-white shadow-sm dark:bg-zinc-900"
              style={{ "--delay": `${index * 120}ms` } as React.CSSProperties}
            >
              <div className="relative h-48 overflow-hidden bg-gray-200 dark:bg-gray-800">
                <img
                  src={project.image}
                  alt={project.title}
                  className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-110 motion-reduce:group-hover:scale-100"
                  onError={(e) => {
                    (e.target as HTMLImageElement).src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 100'%3E%3Crect fill='%23F3F4F6' width='200' height='100'/%3E%3Ctext fill='%239CA3AF' font-family='sans-serif' font-size='12' x='50%25' y='50%25' text-anchor='middle' dy='.3em'%3EProject Image%3C/text%3E%3C/svg%3E";
                  }}
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent opacity-0 transition-opacity group-hover:opacity-100" />
                <div className="absolute bottom-4 left-4 right-4 flex gap-2 opacity-0 transition-all duration-300 group-hover:translate-y-0 group-hover:opacity-100">
                  <a
                    href={project.demoUrl}
                    className="flex-1 rounded-lg bg-white/20 py-2 text-center text-sm font-medium text-white backdrop-blur-sm hover:bg-white/30"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Live Demo
                  </a>
                  <a
                    href={project.repoUrl}
                    className="flex-1 rounded-lg bg-white/20 py-2 text-center text-sm font-medium text-white backdrop-blur-sm hover:bg-white/30"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    GitHub
                  </a>
                </div>
              </div>
              <div className="flex flex-1 flex-col p-6">
                <h3 className="mb-2 text-xl font-bold text-gray-900 dark:text-white">
                  {project.title}
                </h3>
                <p className="mb-4 flex-1 text-gray-600 dark:text-gray-300">
                  {project.description}
                </p>
                <div className="flex flex-wrap gap-2">
                  {project.tags.map((tag) => (
                    <span
                      key={tag}
                      className="rounded-full bg-teal-50 px-3 py-1 text-sm font-medium text-teal-800 dark:bg-teal-900/30 dark:text-teal-200"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
