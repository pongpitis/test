# Supabase Setup Instructions

## Step 1: Create a Supabase Account
1. Go to [supabase.com](https://supabase.com)
2. Click "Start your project" or "Sign Up"
3. Create a new account

## Step 2: Create a New Project
1. Click "Create a new project"
2. Fill in your project details:
   - Name: Your project name
   - Database Password: Choose a strong password
   - Region: Choose a region close to your users
3. Wait for the project to provision (~3-5 minutes)

## Step 3: Get Your Project Credentials
1. Go to your project dashboard
2. Navigate to **Project Settings** > **API**
3. Copy the following:
   - **Project URL** (e.g., `https://your-project.supabase.co`)
   - **anon/public key** (starts with `eyJ...`)

## Step 4: Configure Environment Variables
1. Copy `.env.local.example` to `.env.local`:
   ```bash
   cp .env.local.example .env.local
   ```
2. Edit `.env.local` and add your credentials:
   ```env
   NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
   ```

## Step 5: Enable GitHub Auth in Supabase
1. Go to **Authentication** > **Providers**
2. Enable **GitHub**
3. Get your GitHub OAuth credentials from [GitHub Developer Settings](https://github.com/settings/developers)
4. Add the credentials in Supabase:
   - Client ID
   - Client Secret
5. Set the **Redirect URL** to: `https://yourdomain.com/api/auth/callback`
   (For local development: `http://localhost:3000/api/auth/callback`)

## Step 6: Configure GitHub OAuth
In GitHub Developer Settings:
- Set the **Authorization callback URL** to your deploy URL's callback route

## Step 7: Restart Your Dev Server
```bash
npm run dev
```

## Testing
1. Visit your app
2. Click "Sign In" in the header
3. You should be redirected to GitHub for authentication
4. After signing in, you'll be redirected back to your app

## Optional: Server-Side Operations
For server-side operations (like database queries), also add:
```env
SUPABASE_SERVICE_KEY=your_supabase_service_role_key
```
