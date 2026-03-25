# KrushiMitra - Next.js Frontend

Modern, responsive web dashboard for the KrushiMitra farmer-to-market trading platform.

## Features

- **Next.js 16** with App Router and TypeScript
- **Tailwind CSS v4** for styling
- **Zustand** for state management
- **TanStack Query** for data fetching
- **Radix UI** components for accessible UI
- **Multi-language support** (Marathi, Hindi, English)
- **Role-based dashboards** (Farmer, Buyer, Admin)
- **Responsive design** for mobile, tablet, desktop

## Project Structure

```
frontend/
├── app/
│   ├── auth/                    # Authentication pages
│   │   ├── login/
│   │   ├── verify-otp/
│   │   └── select-role/
│   ├── dashboard/               # Dashboard layouts & pages
│   │   ├── farmer/
│   │   ├── buyer/
│   │   └── admin/
│   ├── layout.tsx              # Root layout
│   ├── page.tsx                # Root page
│   ├── providers.tsx           # App providers
│   └── globals.css             # Global styles
├── components/
│   └── ui/                     # Reusable UI components
├── lib/
│   ├── api.ts                  # API client
│   ├── store/                  # Zustand stores
│   ├── utils.ts                # Utility functions
│   └── auth-utils.ts           # Auth utilities
├── i18n/                        # Internationalization
├── middleware.ts               # Next.js middleware
└── next.config.ts             # Next.js configuration
```

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Create .env file
cp .env.example .env.local

# Update environment variables
# - NEXT_PUBLIC_API_BASE_URL
# - Firebase config
# - Google Maps API key
```

### Development

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Build

```bash
npm run build
npm start
```

## Environment Variables

See `.env.example` for required environment variables.

**Key Config:**

- `NEXT_PUBLIC_API_BASE_URL` - FastAPI backend URL (default: http://localhost:8000/api/v1)
- `NEXT_PUBLIC_FIREBASE_*` - Firebase credentials
- `NEXT_PUBLIC_GROK_API_KEY` - Grok AI API key
- `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` - Google Maps API key

## Architecture

### Authentication Flow

1. User enters phone → OTP sent via Firebase
2. User verifies OTP → JWT token issued by FastAPI
3. Token stored in Zustand + browser storage
4. Protected routes require valid token

### State Management

- **Zustand** stores for auth, user data
- **TanStack Query** for server state & API caching
- Persistent storage for auth tokens

### API Integration

- Axios client with interceptors
- Automatic token injection in requests
- Global error handling (401 → logout)

## Tech Stack

| Category         | Tool            |
| ---------------- | --------------- |
| Framework        | Next.js 16      |
| Language         | TypeScript      |
| Styling          | Tailwind CSS v4 |
| UI Components    | Radix UI        |
| State Management | Zustand         |
| Data Fetching    | TanStack Query  |
| HTTP Client      | Axios           |
| i18n             | next-intl       |
| Icons            | Lucide React    |

## Development Tips

- Check `lib/api.ts` for all API endpoints
- Use `useAuthStore()` from `lib/store/auth` for auth state
- Add new UI components in `components/ui/`
- Translations in `i18n/messages.ts`

## Next Steps

**Phase 2** - Connect to FastAPI backend  
**Phase 3** - Farmer listing feature  
**Phase 4** - Market prices + ML predictions  
**Phase 5** - Grok AI chatbot  
**Phase 6** - Buyer + Orders  
**Phase 7** - Admin panel  
**Phase 8** - Polish & testing

---

Built for KrushiMitra 🌾🧑‍🌾
