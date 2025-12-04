# Stock Loading (Custom Module for Odoo 18)

## Overview

**Stock Loading** adalah dokumen permintaan muat barang yang dibuat oleh tim PED (Penjualan Distribusi). Dokumen ini menjadi sumber untuk pembuatan **Internal Transfer (Stock Picking)** sesuai permintaan salesman dan distributor. Modul ini memisahkan **dokumen bisnis** (request) dari **dokumen stok operasional** (picking) sehingga lebih aman, mudah diaudit, dan fleksibel untuk proses bisnis PED.

## Manual Testing Guide

### 1. Preparation
- Login sebagai user dengan **Stock Loading › User**.
- Pastikan ada produk (type = *Storable*).
- Pastikan location internal tersedia untuk Source dan Destination.

### 2. Create Document
1. Buka menu: **Inventory → PED Loading**.
2. Klik **Create**.
3. Isi:
   - Distributor
   - Date
   - Company
4. Tambahkan Lines berisi:
   - Product
   - UoM
   - Quantity
   - Source Location
   - Destination Location  
   Coba kombinasi:
   - Beberapa baris dengan source **sama**
   - Beberapa baris dengan source **berbeda**

### 3. Confirm
Klik **Confirm**. Verifikasi:
- State berubah menjadi `Confirmed`.
- `name` terisi otomatis (sequence).
- Form menjadi **readonly** (kecuali button).

### 4. Validate (Done)
Klik **Validate**. Verifikasi:
- Internal Transfer terbentuk sesuai grouping location.
- Smart button **Transfers** muncul.
- Setiap picking:
  - Tipe = Internal
  - Location sesuai grouping
  - State = Done
  - Lines sesuai pemetaan source → destination
- State Stock Loading = `Done`.

### 5. Cancel
- Pada dokumen **Draft/Confirmed**, klik **Cancel** → state = `Cancelled`.
- Jika dokumen sudah punya picking **Done**, Cancel harus gagal dan muncul pesan:
  **"Cannot cancel because there are completed (Done) Internal Transfers."**

### 6. Reset to Draft
- Pada dokumen Cancelled, klik **Reset to Draft**.
- Pastikan:
  - State kembali `Draft`.
  - Picking terkait (non-done) terhapus atau tidak terikat.

### 7. Company Domain
Jika user memiliki multi company:
- Ganti active company.
- Pastikan list **Stock Loading** hanya menampilkan dokumen untuk company aktif.



