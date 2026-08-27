const skillCategories = [
  {
    title: "Frontend",
    skills: [
      { name: "React", level: "Expert" },
      { name: "Next.js", level: "Expert" },
      { name: "TypeScript", level: "Advanced" },
      { name: "Tailwind CSS", level: "Advanced" },
      { name: "HTML5/CSS3", level: "Expert" },
    ],
  },
  {
    title: "Backend",
    skills: [
      { name: "Node.js", level: "Advanced" },
      { name: "Express", level: "Advanced" },
      { name: "PostgreSQL", level: "Intermediate" },
      { name: "MongoDB", level: "Intermediate" },
      { name: "REST APIs", level: "Expert" },
    ],
  },
  {
    title: "Tools & DevOps",
    skills: [
      { name: "Git/GitHub", level: "Expert" },
      { name: "Docker", level: "Intermediate" },
      { name: "AWS", level: "Intermediate" },
      { name: "CI/CD", level: "Advanced" },
      { name: "Figma", level: "Intermediate" },
    ],
  },
];

export function Skills() {
  return (
    <section id="skills" className="py-20 sm:py-32">
      <div className="container mx-auto px-4">
        <div className="mb-16 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl dark:text-white">
            My Skills
          </h2>
          <p className="max-w-2xl mx-auto text-lg text-gray-600 dark:text-gray-300">
            Technologies and tools I work with to build modern web applications
          </p>
        </div>

        <div className="grid gap-12 md:grid-cols-3">
          {skillCategories.map((category, categoryIndex) => (
            <div
              key={category.title}
              className="hover-lift animate-fade-up rounded-2xl border border-gray-200 bg-white p-6 shadow-sm dark:border-gray-800 dark:bg-zinc-900"
              style={
                { "--delay": `${categoryIndex * 120}ms` } as React.CSSProperties
              }
            >
              <h3 className="mb-6 text-xl font-semibold text-gray-900 dark:text-white">
                {category.title}
              </h3>
              <div className="space-y-4">
                {category.skills.map((skill, skillIndex) => (
                  <div key={skill.name}>
                    <div className="mb-2 flex items-center justify-between">
                      <span className="text-gray-700 dark:text-gray-300">
                        {skill.name}
                      </span>
                      <span className="text-sm font-medium text-teal-700 dark:text-teal-300">
                        {skill.level}
                      </span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-gray-100 dark:bg-gray-800">
                      <div
                        className={`animate-bar h-full rounded-full ${
                          skill.level === "Expert"
                            ? "bg-teal-700 dark:bg-teal-600"
                            : skill.level === "Advanced"
                              ? "bg-teal-600 dark:bg-teal-500"
                              : "bg-teal-500 dark:bg-teal-400"
                        }`}
                        style={
                          {
                            width:
                              skill.level === "Expert"
                                ? "90%"
                                : skill.level === "Advanced"
                                  ? "75%"
                                  : "60%",
                            "--delay": `${categoryIndex * 120 + skillIndex * 80 + 200}ms`,
                          } as React.CSSProperties
                        }
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
