# QueryQuest HelpDeskTicketingSystem API & WebSocket Reference

Base URL: `http://localhost:8080` (configurable via `--base-url`).
All REST responses wrap payloads in `ApiResponse<T>`:
```json
{
  "success": true,
  "message": "...",
  "data": {}
}
```

---

## 1. Authentication (`/api/auth`) — Public

| Method | Endpoint | Body / Params | Notes |
|---|---|---|---|
| `POST` | `/api/auth/register` | `{ name, email, password, role?, departmentId? }` | `name`: 2–100 chars; `password`: >= 6 chars (`ADMIN`/`SUPPORT_STAFF` forced to `USER`) |
| `POST` | `/api/auth/login` | `{ email, password }` | Returns JWT access token & user info |
| `GET` | `/api/auth/verify-email?token=...` | Query `token` | Activates email verification |
| `POST` | `/api/auth/resend-verification` | `{ email }` | Resends verification email |
| `POST` | `/api/auth/forgot-password` | `{ email }` | Sends password reset code/token |
| `POST` | `/api/auth/verify-reset-code` | `{ email, code }` | Returns verified reset token |
| `POST` | `/api/auth/reset-password` | `{ token, newPassword }` | Resets password |

Authenticated requests require header:
`Authorization: Bearer <JWT_TOKEN>`

---

## 2. Tickets (`/api/tickets`) — Authenticated

| Method | Endpoint | Role | Payload / Query Params |
|---|---|---|---|
| `POST` | `/api/tickets` (`application/json`) | `USER` | `{ title (5-200), description (>=10), priority (LOW\|MEDIUM\|HIGH\|CRITICAL), departmentId }` |
| `POST` | `/api/tickets` (`multipart/form-data`) | `USER` | Part `ticket` (JSON) + optional Part `file` (max 10 MB) |
| `GET` | `/api/tickets` | `USER`, `ADMIN` | Query: `keyword`, `status`, `priority`, `departmentId`, `page` (0), `size` (10), `sortBy` (`createdAt`), `sortDir` (`desc`) |
| `GET` | `/api/tickets/{id}` | Owner or `ADMIN` | Returns full `TicketResponse` |
| `PATCH` | `/api/tickets/{id}/status` | Owner (`CLOSED` only) or `ADMIN` | `{ status: "OPEN" \| "IN_PROGRESS" \| "RESOLVED" \| "CLOSED" }` |
| `PATCH` | `/api/tickets/{id}/assign` | `ADMIN` | `{ assignedToId }` (assignee must have `ADMIN` role; auto-moves `OPEN` -> `IN_PROGRESS`) |

---

## 3. Ticket Messages & Real-Time WebSocket

### REST (`/api/tickets/{ticketId}/messages`)
- `POST /api/tickets/{ticketId}/messages` — Body: `{ message }` (rejects if ticket is `CLOSED`; only ticket creator or `ADMIN`)
- `GET /api/tickets/{ticketId}/messages` — Returns ordered message history for the ticket

### STOMP over SockJS WebSocket (`/ws`)
- Handshake endpoint: `/ws` (SockJS enabled)
- Broker prefixes: `/topic`, `/queue`
- App destination prefix: `/app`
- User destination prefix: `/user`
- **Subscribe to ticket updates:** `/topic/ticket/{ticketId}`
- **Send message via WS:** `/app/ticket/{ticketId}/send` with payload `{ "message": "..." }`

---

## 4. CampusBot AI (`/api/ai`)

| Method | Endpoint | Auth | Notes |
|---|---|---|---|
| `POST` | `/api/ai/ask` | Public (if authenticated, enables auto-ticket creation & user log linking) | Body: `{ question (<=4000), context? (<=120) }`; Header: `X-Session-ID` |
| `GET` | `/api/ai/suggestions?context=...` | Public | Default context: `Academic queries`; also `Administrative queries` |
| `GET` | `/api/ai/health` | Public | Returns Google Gemini CampusBot AI status & active model |
| `GET` | `/api/ai/history` | Authenticated | Returns user's `AILogResponse` list |
| `DELETE` | `/api/ai/history/{sessionId}` | Authenticated | Clears session conversation logs |
| `GET` | `/api/ai/logs` | `ADMIN` | Returns all `AILogResponse` entries |

---

## 5. FAQs, Announcements, Feedback, Notifications, Departments, Profile

- **Departments:**
  - `GET /api/departments` (Public)
  - `POST /api/admin/departments` (`ADMIN`): `{ departmentName }`
  - `GET /api/admin/departments` (`ADMIN`)
  - `DELETE /api/admin/departments/{id}` (`ADMIN`)
- **FAQs:**
  - `GET /api/faqs` (Public; optional `search`, `category`)
  - `GET /api/faqs/categories` (Public)
  - `POST /api/faqs` (`ADMIN`): `{ question (<=500), answer, category (<=100) }`
  - `PUT /api/faqs/{id}` (`ADMIN`)
  - `DELETE /api/faqs/{id}` (`ADMIN`)
- **Announcements:**
  - `GET /api/announcements` (Authenticated; optional `category`)
  - `POST /api/announcements` (`ADMIN`)
- **Feedback:**
  - `POST /api/feedbacks` (Authenticated): `{ aiRating (1-5), staffRating (1-5), overallRating (1-5), comment }`
  - `GET /api/feedbacks` (`ADMIN`)
  - `GET /api/feedbacks/ratings` (`ADMIN`)
- **Notifications:**
  - `GET /api/notifications`, `GET /api/notifications/unread`, `GET /api/notifications/unread-count`
  - `PUT /api/notifications/{id}/read`, `POST /api/notifications/read-all`
- **Profile:**
  - `GET /api/profile`, `PUT /api/profile`
- **Admin Users & Analytics (`ADMIN`):**
  - `GET /api/admin/users`, `PATCH /api/admin/users/{id}/role?role=USER|SUPPORT_STAFF|ADMIN`, `PATCH /api/admin/users/{id}/toggle-active`, `DELETE /api/admin/users/{id}`
  - `GET /api/admin/analytics` — Returns ticket counts, average resolution hours, `aiResolutionPercentage`, `mostAskedQuestions`, `dailyQueries`, `peakUsageHours`, and `sentimentDistribution`.
