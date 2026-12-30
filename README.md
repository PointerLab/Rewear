# ♻️ **ReWear**
### 🌿 *A Personal Project on Sustainable Fashion*

---

## 🧵 **Problem Statement:**
**ReWear – Community Clothing Exchange**

> Develop ReWear, a web-based platform that enables users to exchange unused clothing  
> through direct swaps or a point-based redemption system.  
> The goal is to promote sustainable fashion 🌱 and reduce textile waste by encouraging  
> users to reuse wearable garments instead of discarding them.

---

## ✨ **Overview**
ReWear connects eco-conscious communities and promotes circular fashion through:
- 📦 **Direct Swaps** between users
- 🎟 **Point-based redemptions**
- 📸 Easy item listing with photos & tags
- 🛡️ Admin moderation to keep listings clean and safe

---

## 👥 **Team Members**

| Role | Name | ✉️ Email |
|--|--|--|
| 🎨 Leader | **Aditya Prakash Singh** | prakashaditya113@gmail.com |
| 💻 Member 1 | **Manish Suthar** | manishsuthar.dev@gmail.com |
| 🗄️ Member 2 | **Dev Rajesh Gupta** | devrajsinhgharia2007@gmail.com |

---

## 🌱 **Mockup & UI Preview**
Check our interactive mockup 👉 [Excalidraw Link](https://app.excalidraw.com/l/65VNwvy7c4X/zEqG7IJrg0)

---

## ✨ Features

- ⚛️ Built with React + Vite + TypeScript
- 🎨 Styled using Tailwind CSS & shadcn/ui
- 🧩 Radix UI primitives for accessibility
- 📦 React Query for data fetching & caching
- 🧰 Modern login page & component structure
- ⚡ Fast builds & great DX
- 📱 Mobile-first & responsive design

---

## 📦 Tech Stack

| Tech                          | Purpose                                    |
|:------------------------------|:--------------------------------------------|
| React + TypeScript           | Frontend framework                         |
| Vite                         | Build tool & dev server                    |
| Tailwind CSS                 | Utility-first styling                      |
| shadcn/ui                    | Prebuilt, accessible UI components         |
| Radix UI                     | Low-level UI primitives                    |
| React Router                 | Client-side routing                        |
| @tanstack/react-query        | API data fetching & caching                |
| Django REST Framework        | Backend API                                |
| Firebase Authentication      | Sign-in; the API verifies its ID tokens    |

---

## 🚀 Getting Started

You need Python 3.12+ and Node.js 20+.

```bash
git clone https://github.com/PointerLab/Rewear.git
cd Rewear
```

**Backend** (http://localhost:8000)

```bash
./backend/setup.sh        # virtualenv, dependencies, .env and migrations
cd backend
./venv/bin/python manage.py runserver
```

Local development uses SQLite. To use Postgres, or before deploying, set the
variables described in [`backend/.env.example`](backend/.env.example). For access
to `/admin/`, set `DJANGO_SUPERUSER_PASSWORD` in `backend/.env` and run
`./venv/bin/python create_superuser.py`.

**Frontend** (http://localhost:5173), in a second terminal

```bash
cd frontend
npm install
npm run dev
```

If the API is not at `http://localhost:8000/api`, set `VITE_API_URL`
(see [`frontend/.env.example`](frontend/.env.example)).

### ✅ Checks

```bash
cd backend && ./venv/bin/python manage.py test
cd frontend && npm run typecheck && npm run lint && npm run build
```

## 📸 Screenshots

<img src='./demo/11.png'> <img src='./demo/12.png'> <img src='./demo/13.png'> <img src='./demo/14.png'> <img src='./demo/15.png'> <img src='./demo/16.png'>

## 🚀 Goal
  
  Make sustainable fashion accessible and fun by building a trusted, user-friendly platform to swap and reuse clothes instead of letting them go to waste.

## 🙌 Acknowledgments

Thanks to everyone who supported and contributed to this project. We aim to empower communities to embrace circular fashion and make a difference! 🌍✨
