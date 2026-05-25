# lumina-ui — Angular 19 Frontend

LuminaShop Angular 19 standalone frontend application.

## Tech Stack

- Angular 19 + TypeScript (Standalone Components)
- SCSS styling
- Lazy-loaded routes with auth guard
- HTTP interceptor for auth tokens

## Getting Started

```bash
npm install
ng serve
# App runs at http://localhost:4200
```

## Scripts

| Command | Description |
|---------|-------------|
| `npm start` | Start dev server |
| `npm run build` | Production build |
| `npm test` | Run unit tests |
| `npm run lint` | Lint code |

## Folder Structure

```
src/app/
├── components/     # Reusable UI components
├── pages/          # Route-level page components
├── services/       # HTTP & business logic services
└── shared/         # Models, guards, interceptors
```
