"use client";

import { useSession } from '@/contexts/SessionContext';
import { Loader2, LogIn } from 'lucide-react';
import Link from 'next/link';

export function SignInButton() {
  const { signIn, isLoading } = useSession();

  if (isLoading) {
    return <Loader2 className="h-5 w-5 animate-spin" />;
  }

  return (
    <button
      onClick={signIn}
      className="flex items-center gap-2 rounded-md bg-violet-600 px-4 py-2 text-sm font-medium text-white hover:bg-violet-700 focus:outline-none focus:ring-2 focus:ring-violet-500 focus:ring-offset-2 dark:focus:ring-offset-gray-900 transition-colors"
    >
      <LogIn className="h-4 w-4" />
      Sign In
    </button>
  );
}

export function SignedInMenu() {
  const { user, signOut, isLoading } = useSession();

  if (isLoading) {
    return <Loader2 className="h-5 w-5 animate-spin" />;
  }

  return (
    <div className="flex items-center gap-4">
      <div className="hidden md:flex items-center gap-2">
        {user?.email && (
          <span className="text-sm text-gray-600 dark:text-gray-300">
            {user.email}
          </span>
        )}
      </div>
      <button
        onClick={signOut}
        className="flex items-center gap-2 rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:text-gray-300 dark:hover:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 dark:focus:ring-offset-gray-900 transition-colors"
      >
        Sign Out
      </button>
    </div>
  );
}
