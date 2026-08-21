"use client";

export function Pet() {
  return (
    <section id="pet" className="py-20 sm:py-32 bg-gray-50 dark:bg-zinc-900/50">
      <div className="container mx-auto px-4">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="mb-6 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl dark:text-white">
            My Pet
          </h2>
          <p className="mb-6 text-lg leading-relaxed text-gray-600 dark:text-gray-300">
            I'm a dog lover and have a wonderful furry friend who keeps me company
            during coding sessions.
          </p>
          <p className="mb-6 text-lg leading-relaxed text-gray-600 dark:text-gray-300">
            [Add your pet's name, breed, and a short description here]
          </p>
          <div className="mt-8 flex justify-center">
            <img
              src="/pet.jpg"
              alt="My Pet"
              className="h-64 w-auto rounded-lg shadow-lg"
              onError={(e) => {
                (e.target as HTMLImageElement).src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='200'%3E%3Crect fill='%23E5E7EB' width='300' height='200'/%3E%3Ctext fill='%239CA3AF' font-family='sans-serif' font-size='14' x='150' y='100' text-anchor='middle' dy='.3em'%3EAdd your pet photo here%3C/text%3E%3C/svg%3E";
              }}
            />
          </div>
          <p className="mt-4 text-sm text-gray-500 dark:text-gray-400">
            [Add a caption for your pet photo]
          </p>
        </div>
      </div>
    </section>
  );
}
