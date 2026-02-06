# Git Setup Guide - Frontend & Backend

## ✅ Current Status

Both repositories have been initialized and committed!

### Backend Repository
- **Location:** `C:\Users\admin\Desktop\disasteraid\backend`
- **Branch:** `feature/fullstack-architecture`
- **Status:** ✅ Clean working tree
- **Commit:** Initial backend setup with FastAPI and Streamlit

### Frontend Repository
- **Location:** `C:\Users\admin\Desktop\disasteraid\frontend`
- **Branch:** `feature/fullstack-architecture`
- **Status:** ✅ Clean working tree
- **Commit:** Initial frontend setup with React and Vite

---

## 🚀 Next Steps: Push to GitHub

### Option 1: Create New GitHub Repositories

If you need to create new GitHub repos:

**1. Create Backend Repository on GitHub**
- Go to https://github.com/new
- Repository name: `disasteraid-backend`
- Description: "Python backend with FastAPI and Streamlit for disaster aid platform"
- Visibility: Public or Private
- **Don't** initialize with README, .gitignore, or license
- Click "Create repository"

**2. Create Frontend Repository on GitHub**
- Go to https://github.com/new
- Repository name: `disasteraid-frontend`
- Description: "React frontend for disaster awareness and aid distribution platform"
- Visibility: Public or Private
- **Don't** initialize with README, .gitignore, or license
- Click "Create repository"

**3. Link and Push Backend**
```bash
cd backend
git remote add origin https://github.com/YOUR_USERNAME/disasteraid-backend.git
git push -u origin feature/fullstack-architecture
```

**4. Link and Push Frontend**
```bash
cd frontend
git remote add origin https://github.com/YOUR_USERNAME/disasteraid-frontend.git
git push -u origin feature/fullstack-architecture
```

---

### Option 2: Push to Existing Repository (Monorepo)

If you want to keep both in one repository:

**1. Initialize git in the root `disasteraid/` folder**
```bash
cd c:\Users\admin\Desktop\disasteraid
git init
git add .
git commit -m "Full-stack disaster aid platform with FastAPI backend and React frontend"
git checkout -b feature/fullstack-architecture
```

**2. Link to existing GitHub repo**
```bash
git remote add origin https://github.com/spryzen-devs/disasteraid.git
git push -u origin feature/fullstack-architecture
```

---

## 📋 Quick Commands Reference

### Check Status
```bash
# Backend
cd backend
git status
git branch

# Frontend
cd frontend
git status
git branch
```

### Add Remote Origin
```bash
# Backend
cd backend
git remote add origin <GITHUB_URL>
git remote -v  # Verify

# Frontend
cd frontend
git remote add origin <GITHUB_URL>
git remote -v  # Verify
```

### Push to GitHub
```bash
# Backend
cd backend
git push -u origin feature/fullstack-architecture

# Frontend
cd frontend
git push -u origin feature/fullstack-architecture
```

### Switch Branches
```bash
# Create and switch to main
git checkout -b main

# Switch back to feature branch
git checkout feature/fullstack-architecture
```

---

## 🌳 Recommended Repository Structure

### Option A: Separate Repositories (Microservices Style)

**Benefits:**
- Independent deployment
- Separate versioning
- Different access controls
- Smaller repo sizes

**Repositories:**
1. `disasteraid-backend` (Python)
2. `disasteraid-frontend` (React)

### Option B: Monorepo (Single Repository)

**Benefits:**
- Easier cross-stack changes
- Single source of truth
- Simplified CI/CD
- Better coordination

**Repository:**
1. `disasteraid` (Root with frontend/ and backend/ folders)

---

## 🔐 .gitignore Files

Both repositories already have proper .gitignore files:

**Backend (.gitignore):**
```gitignore
__pycache__/
*.pyc
venv/
.env
*.egg-info/
```

**Frontend (.gitignore):**
```gitignore
node_modules/
dist/
.env.local
*.log
```

---

## 📝 Git Workflow

### Daily Development

**1. Start New Feature**
```bash
git checkout -b feature/new-feature-name
```

**2. Make Changes & Commit**
```bash
git add .
git commit -m "Descriptive commit message"
```

**3. Push to GitHub**
```bash
git push origin feature/new-feature-name
```

**4. Create Pull Request**
- Go to GitHub
- Click "Compare & pull request"
- Review changes
- Merge when ready

### Syncing Changes

**Pull Latest Changes:**
```bash
git checkout main
git pull origin main
```

**Update Feature Branch:**
```bash
git checkout feature/fullstack-architecture
git merge main
```

---

## 🎯 Recommended Next Steps

### 1. Create GitHub Repositories

Choose one of:
- [ ] Two separate repos (backend + frontend)
- [ ] One monorepo (both together)

### 2. Add Remote Origins

```bash
# Backend
cd backend
git remote add origin <YOUR_BACKEND_REPO_URL>

# Frontend
cd frontend
git remote add origin <YOUR_FRONTEND_REPO_URL>
```

### 3. Push Both

```bash
# Backend
cd backend
git push -u origin feature/fullstack-architecture

# Frontend
cd frontend
git push -u origin feature/fullstack-architecture
```

### 4. Create Pull Requests (Optional)

If you want to merge to main:
- Create PR on GitHub
- Review changes
- Merge feature branch to main

---

## 📊 Current Git State

### Backend
```
Repository: C:/Users/admin/Desktop/disasteraid/backend/.git/
Branch: * feature/fullstack-architecture
        master
Status: Clean working tree
Files: 38 files committed
```

### Frontend
```
Repository: C:/Users/admin/Desktop/disasteraid/frontend/.git/
Branch: * feature/fullstack-architecture
        master
Status: Clean working tree
Files: 29 files committed
```

---

## ⚠️ Important Notes

1. **Don't commit `.env` files** - They contain sensitive configuration
   - Already in .gitignore ✅

2. **Don't commit `node_modules/`** - Too large, installed via npm
   - Already in .gitignore ✅

3. **Don't commit `__pycache__/`** - Python compiled files
   - Already in .gitignore ✅

4. **Don't commit `venv/`** - Python virtual environment
   - Already in .gitignore ✅

---

## 🚀 Ready to Push!

Both repositories are ready. Just add your GitHub remote URLs and push!

**Example for separate repos:**

```bash
# Backend
cd C:\Users\admin\Desktop\disasteraid\backend
git remote add origin https://github.com/YOUR_USERNAME/disasteraid-backend.git
git push -u origin feature/fullstack-architecture

# Frontend
cd C:\Users\admin\Desktop\disasteraid\frontend
git remote add origin https://github.com/YOUR_USERNAME/disasteraid-frontend.git
git push -u origin feature/fullstack-architecture
```

**You'll see:**
```
Enumerating objects: 50, done.
Counting objects: 100% (50/50), done.
Delta compression using up to 8 threads
Compressing objects: 100% (45/45), done.
Writing objects: 100% (50/50), 25.67 KiB | 1.28 MiB/s, done.
Total 50 (delta 12), reused 0 (delta 0)
To https://github.com/YOUR_USERNAME/disasteraid-backend.git
 * [new branch]      feature/fullstack-architecture -> feature/fullstack-architecture
branch 'feature/fullstack-architecture' set up to track 'origin/feature/fullstack-architecture'.
```

---

**Status:** ✅ Git repositories initialized and ready to push!  
**Next:** Add remote origins and git push
