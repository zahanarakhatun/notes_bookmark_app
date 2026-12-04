<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Notes & Bookmark Vault</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
  <nav class="navbar navbar-dark bg-dark mb-4">
    <div class="container">
      <span class="navbar-brand mb-0 h1">Notes &amp; Bookmark Vault</span>
      <div>
        <a href="/api/items/" class="btn btn-outline-light btn-sm me-2">API Items</a>
        <a href="/admin/" class="btn btn-outline-warning btn-sm">Admin</a>
      </div>
    </div>
  </nav>

  <div class="container pb-5">
    <div class="alert alert-info d-flex justify-content-between align-items-center" id="authBanner">
      <span>API ব্যবহার করতে লগইন করা থাকতে হবে।</span>
      <a href="/api-auth/login/?next=/" class="btn btn-sm btn-primary">Login</a>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <h5 class="card-title mb-3">Add Note or Bookmark</h5>
        <form id="itemForm" class="row g-3">
          <div class="col-md-3">
            <select class="form-select" id="itemType">
              <option value="NOTE">Note</option>
              <option value="BOOKMARK">Bookmark</option>
            </select>
          </div>
          <div class="col-md-5">
            <input type="text" class="form-control" id="title" placeholder="Title" required>
          </div>
          <div class="col-md-4">
            <input type="text" class="form-control" id="tags" placeholder="Tags (e.g. django, drf)">
          </div>
          <div class="col-md-6">
            <input type="url" class="form-control" id="url" placeholder="URL (for bookmark, e.g. https://...)">
          </div>
          <div class="col-md-6">
            <input type="text" class="form-control" id="content" placeholder="Note content or description">
          </div>
          <div class="col-12">
            <button type="submit" class="btn btn-primary">Save Item</button>
          </div>
        </form>
      </div>
    </div>

    <div class="row mb-3 g-2">
      <div class="col-md-4">
        <select class="form-select" id="filterType">
          <option value="">All Types</option>
          <option value="NOTE">Notes Only</option>
          <option value="BOOKMARK">Bookmarks Only</option>
        </select>
      </div>
      <div class="col-md-8">
        <input type="search" class="form-control" id="searchInput" placeholder="Search by title, content, tag, or URL...">
      </div>
    </div>

    <div id="itemsList" class="row g-3"></div>
  </div>

  <script>
    function getCookie(name) {
      let cookieValue = null;
      if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
          const cookie = cookies[i].trim();
          if (cookie.substring(0, name.length + 1) === (name + '=')) {
            cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
            break;
          }
        }
      }
      return cookieValue;
    }

    async function loadItems() {
      const typeVal = document.getElementById('filterType').value;
      const qVal = document.getElementById('searchInput').value.trim();
      const params = new URLSearchParams();
      if (typeVal) params.append('type', typeVal);
      if (qVal) params.append('q', qVal);

      const res = await fetch('/api/items/?' + params.toString());
      const container = document.getElementById('itemsList');
      const banner = document.getElementById('authBanner');

      if (res.status === 401 || res.status === 403) {
        banner.classList.remove('d-none');
        container.innerHTML = '<div class="col-12"><div class="alert alert-warning">আপনার সেভ করা আইটেম দেখতে ও যোগ করতে আগে Login করুন।</div></div>';
        return;
      }

      banner.classList.add('d-none');
      const data = await res.json();
      const items = Array.isArray(data) ? data : (data.results || []);

      if (!items.length) {
        container.innerHTML = '<div class="col-12"><p class="text-muted">কোনো Note বা Bookmark পাওয়া যায়নি।</p></div>';
        return;
      }

      container.innerHTML = items.map(item => `
        <div class="col-md-6">
          <div class="card shadow-sm h-100 ${item.is_pinned ? 'border-primary' : ''}">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <span class="badge ${item.item_type === 'BOOKMARK' ? 'bg-success' : 'bg-secondary'}">${item.item_type}</span>
                <button class="btn btn-sm ${item.is_pinned ? 'btn-warning' : 'btn-outline-secondary'}" onclick="togglePin(${item.id})">
                  ${item.is_pinned ? 'Pinned' : 'Pin'}
                </button>
              </div>
              <h5 class="card-title">${item.title}</h5>
              ${item.url ? `<p class="mb-1"><a href="${item.url}" target="_blank" rel="noopener">${item.url}</a></p>` : ''}
              ${item.content ? `<p class="card-text text-muted">${item.content}</p>` : ''}
              ${item.tags ? `<small class="text-primary d-block mb-2">Tags: ${item.tags}</small>` : ''}
              <button class="btn btn-sm btn-outline-danger" onclick="deleteItem(${item.id})">Delete</button>
            </div>
          </div>
        </div>
      `).join('');
    }

    document.getElementById('itemForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        item_type: document.getElementById('itemType').value,
        title: document.getElementById('title').value.trim(),
        tags: document.getElementById('tags').value.trim(),
        url: document.getElementById('url').value.trim() || null,
        content: document.getElementById('content').value.trim()
      };

      const res = await fetch('/api/items/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify(payload)
      });

      if (res.ok) {
        e.target.reset();
        loadItems();
      } else {
        alert('আইটেম সেভ করা যায়নি। লগইন করা আছে কি না বা ফিল্ডগুলো ঠিক আছে কি না চেক করুন।');
      }
    });

    async function togglePin(id) {
      await fetch(`/api/items/${id}/toggle_pin/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCookie('csrftoken') }
      });
      loadItems();
    }

    async function deleteItem(id) {
      await fetch(`/api/items/${id}/`, {
        method: 'DELETE',
        headers: { 'X-CSRFToken': getCookie('csrftoken') }
      });
      loadItems();
    }

    document.getElementById('filterType').addEventListener('change', loadItems);
    document.getElementById('searchInput').addEventListener('input', loadItems);
    loadItems();
  </script>
</body>
</html>