"use client";

import { useEffect, useState } from "react";
import { supabase } from "@/lib/supabase";
import { useSession } from "@/contexts/SessionContext";
import { SignInButton } from "@/components/auth/SignInButton";

type Note = {
  id: string;
  author_name: string;
  content: string;
  created_at: string;
};

export function Notes() {
  const { user, isLoading: isSessionLoading } = useSession();
  const [notes, setNotes] = useState<Note[]>([]);
  const [content, setContent] = useState("");
  const [isLoadingNotes, setIsLoadingNotes] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadNotes = async () => {
      const { data, error } = await supabase
        .from("notes")
        .select("id, author_name, content, created_at")
        .order("created_at", { ascending: false });

      if (!error && data) setNotes(data);
      setIsLoadingNotes(false);
    };

    loadNotes();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !content.trim()) return;

    setIsSubmitting(true);
    setError(null);

    const authorName =
      user.user_metadata?.user_name || user.user_metadata?.full_name || user.email || "Anonymous";

    const { data, error } = await supabase
      .from("notes")
      .insert({ user_id: user.id, author_name: authorName, content: content.trim() })
      .select("id, author_name, content, created_at")
      .single();

    if (error) {
      setError(error.message);
    } else if (data) {
      setNotes((prev) => [data, ...prev]);
      setContent("");
    }

    setIsSubmitting(false);
  };

  return (
    <section id="notes" className="py-20 sm:py-32">
      <div className="container mx-auto px-4">
        <div className="max-w-2xl mx-auto">
          <h2 className="mb-6 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl dark:text-white text-center">
            Notes
          </h2>
          <p className="mb-8 text-center text-gray-600 dark:text-gray-300">
            Sign in to leave a note.
          </p>

          {isSessionLoading ? null : user ? (
            <form onSubmit={handleSubmit} className="mb-10 space-y-3">
              <textarea
                value={content}
                onChange={(e) => setContent(e.target.value)}
                maxLength={500}
                rows={3}
                placeholder="Write a note..."
                className="w-full rounded-md border border-gray-300 bg-white px-4 py-2 text-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-violet-500 dark:border-gray-700 dark:bg-zinc-900 dark:text-white"
              />
              {error && <p className="text-sm text-red-600 dark:text-red-400">{error}</p>}
              <button
                type="submit"
                disabled={isSubmitting || !content.trim()}
                className="rounded-md bg-violet-600 px-4 py-2 text-sm font-medium text-white hover:bg-violet-700 disabled:opacity-50"
              >
                {isSubmitting ? "Posting..." : "Post Note"}
              </button>
            </form>
          ) : (
            <div className="mb-10 flex justify-center">
              <SignInButton />
            </div>
          )}

          <div className="space-y-4">
            {isLoadingNotes ? (
              <p className="text-center text-sm text-gray-500 dark:text-gray-400">Loading notes...</p>
            ) : notes.length === 0 ? (
              <p className="text-center text-sm text-gray-500 dark:text-gray-400">No notes yet. Be the first!</p>
            ) : (
              notes.map((note) => (
                <div
                  key={note.id}
                  className="rounded-md border border-gray-200 bg-gray-50 p-4 dark:border-gray-800 dark:bg-zinc-900/50"
                >
                  <p className="text-sm text-gray-900 dark:text-white">{note.content}</p>
                  <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">
                    {note.author_name} · {new Date(note.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
