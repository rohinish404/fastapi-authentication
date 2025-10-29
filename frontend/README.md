# Task Management App - Frontend

A modern, responsive React + TypeScript frontend for the Task Management API featuring authentication, CSRF protection, and a clean user interface built with Tailwind CSS and shadcn/ui components.

## About This Project

This is the frontend client for the Task Management API. It provides a user-friendly interface for managing tasks with secure authentication, automatic token refresh, and role-based access control. The app is built with modern React patterns including hooks, Redux Toolkit for state management, and Axios for API communication with automatic CSRF token handling.

## Features

- User authentication with JWT tokens (stored in HTTP-only cookies)
- Automatic token refresh on expiration
- CSRF token handling for secure state-changing requests
- Role-based UI (User and Admin views)
- Task CRUD operations with real-time updates
- Admin dashboard to view all users' tasks
- Responsive design with Tailwind CSS
- Modern UI components from shadcn/ui
- Protected routes with authentication guards
- Clean and intuitive user experience

## Tech Stack

- **Framework**: React 18.3
- **Language**: TypeScript 5.6
- **Build Tool**: Vite 6.0
- **State Management**: Redux Toolkit 2.5
- **Routing**: React Router 7.0
- **Styling**: Tailwind CSS 4.0
- **UI Components**: shadcn/ui (Radix UI primitives)
- **HTTP Client**: Axios 1.7
- **Icons**: Lucide React
- **Package Manager**: pnpm

## Project Structure

```
frontend/
├── src/
│   ├── api.tsx                # Axios instance with interceptors
│   ├── App.tsx                # Main app component with routing
│   ├── main.tsx               # App entry point
│   ├── components/
│   │   ├── ui/                # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── input.tsx
│   │   │   └── label.tsx
│   │   └── ProtectedRoute.tsx # Auth guard component
│   ├── pages/
│   │   ├── LoginPage.tsx      # Login form
│   │   ├── SignupPage.tsx     # Registration form
│   │   └── DashboardPage.tsx  # Main task dashboard
│   ├── store/
│   │   └── auth/
│   │       └── authSlice.ts   # Redux auth state
│   ├── hooks/
│   │   └── useAuth.ts         # Authentication hook
│   ├── lib/
│   │   └── utils.ts           # Utility functions
│   ├── types.ts               # TypeScript interfaces
│   ├── utils.ts               # API utilities
│   ├── index.css              # Global styles
│   └── vite-env.d.ts          # Vite type declarations
├── public/
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## Prerequisites

- Node.js 18+ or higher
- pnpm (recommended) or npm/yarn
- Backend API running on http://localhost:8000

Install pnpm:
```bash
npm install -g pnpm
```

## Setup and Running Instructions

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

Using pnpm (recommended):
```bash
pnpm install
```

Or using npm:
```bash
npm install
```

### 3. Environment Configuration (Optional)

Create a `.env` file if you need to customize the API URL:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

By default, the app uses `http://localhost:8000/api/v1` as the API base URL.

### 4. Start the Development Server

```bash
pnpm dev
```

Or with npm:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### 5. Build for Production

```bash
pnpm build
```

This creates an optimized production build in the `dist/` directory.

### 6. Preview Production Build

```bash
pnpm preview
```

## Available Scripts

| Script | Description |
|--------|-------------|
| `pnpm dev` | Start development server on port 5173 |
| `pnpm build` | Build for production |
| `pnpm preview` | Preview production build locally |
| `pnpm lint` | Run ESLint for code quality |

## Features Walkthrough

### Authentication Flow

1. **Sign Up**: Create a new account with username, email, and password
2. **Login**: Authenticate with username and password
3. **Auto Refresh**: Access token automatically refreshes when expired
4. **Logout**: Clears all cookies and redirects to login

### Task Management

1. **Create Task**: Add new tasks with title and description
2. **View Tasks**: See all your tasks in a clean card layout
3. **Edit Task**: Inline editing of task title and description
4. **Complete/Undo**: Toggle task completion status
5. **Delete Task**: Remove tasks with confirmation

### Admin Features

- View toggle between "My Tasks" and "All Tasks"
- See all users' tasks with user ID information
- Full CRUD operations on all tasks

## API Integration

The frontend communicates with the backend API using Axios with the following features:

- **Automatic CSRF Token Handling**: Tokens are extracted from response headers and included in subsequent requests
- **Token Refresh**: Automatically refreshes expired access tokens using refresh token
- **Error Handling**: Graceful error handling with user-friendly messages
- **Cookie-based Auth**: Tokens stored in HTTP-only cookies for security

## Component Library

This project uses shadcn/ui components which are:
- Built on Radix UI primitives
- Fully customizable with Tailwind CSS
- Accessible by default
- Copy-paste friendly

## Styling

- **Tailwind CSS 4.0**: Utility-first CSS framework
- **CSS Variables**: Theme customization via CSS custom properties
- **Responsive Design**: Mobile-first approach with breakpoint utilities
- **Dark Mode Ready**: Theme system in place (can be extended)


### Environment Variables

Set `VITE_API_URL` to your production API endpoint before building.

