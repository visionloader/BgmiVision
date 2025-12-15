# Vision Key Store - Admin Panel Access

## 🔐 Admin Login Credentials

**Email:** admin@visionkey.com  
**Password:** admin123

⚠️ **Important:** Please change this password after your first login for security purposes.

---

## 🌐 Website URLs

- **Website:** https://admin-restore-3.preview.emergentagent.com
- **Login Page:** https://admin-restore-3.preview.emergentagent.com/login
- **Admin Dashboard:** https://admin-restore-3.preview.emergentagent.com/admin

---

## ✅ What Was Fixed

### Issue Identified:
The admin user did not exist in the database, preventing admin panel login.

### Solution Implemented:
1. ✅ Extracted and set up the complete VisionLoader website
2. ✅ Installed all backend dependencies (FastAPI, MongoDB drivers, etc.)
3. ✅ Installed all frontend dependencies (React, Tailwind CSS, etc.)
4. ✅ Created admin user in MongoDB database using the create_admin script
5. ✅ Fixed routing issue in App.js to properly redirect admin users to /admin
6. ✅ Configured environment variables correctly
7. ✅ Started both backend and frontend services
8. ✅ Verified admin login functionality

---

## 📊 Admin Dashboard Features

The admin panel includes 4 main sections:

### 1. **Statistics Tab**
   - Total Revenue tracking
   - Today's Revenue with order count
   - Total Users count
   - Active Keys (Sold)
   - Stock Available (Unused keys)

### 2. **Keys Tab**
   - Upload new keys (Day/Week plans)
   - View all keys with status (UNUSED, SOLD, REVOKED)
   - Revoke sold keys if needed
   - Filter keys by status and plan type

### 3. **Orders Tab**
   - View all orders
   - Order details (ID, User ID, Plan, Amount, Status, Date)
   - Track payment status (PENDING, COMPLETED, FAILED)

### 4. **Users Tab**
   - View all registered users
   - User details (Username, Email, Join Date)
   - User management capabilities

---

## 🚀 Services Running

- **Backend:** http://localhost:8001 (FastAPI)
- **Frontend:** http://localhost:3000 (React)
- **Database:** MongoDB on localhost:27017

All services are managed by supervisor and restart automatically.

---

## 📝 Notes

- The website is a digital key store platform
- Users can purchase Day Keys (₹200) or Week Keys (₹700)
- Payment gateway integration is configured
- All authentication uses JWT tokens
- Admin users have full access to manage keys, orders, and users
