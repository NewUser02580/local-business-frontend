// front-end: get CSRF cookie and POST to /api/contact
async function fetchCsrfToken(apiBase) {
    // call endpoint to set cookie and return token
    const res = await fetch(`${apiBase}/api/csrf-token`, { credentials: 'include' });
    if (!res.ok) throw new Error('Unable to fetch CSRF token');
    const data = await res.json();
    return data.csrf_token;
  }
  
  function getCookie(name) {
    const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
    return v ? v.pop() : '';
  }
  
  async function submitContact(apiBase, payload) {
    // Ensure we have a cookie token (double-submit cookie)
    const cookieToken = getCookie('csrf_token');
    if (!cookieToken) {
      // fetch new token (this sets cookie)
      await fetchCsrfToken(apiBase);
    }
  
    const token = getCookie('csrf_token');
    if (!token) throw new Error('Missing CSRF token');
  
    const res = await fetch(`${apiBase}/api/contact`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRF-Token': token
      },
      body: JSON.stringify(payload)
    });
  
    const json = await res.json();
    if (!res.ok) {
      throw new Error(json.detail || 'Request failed');
    }
    return json;
  }
  
  /* Example usage: attach to your form submit */
  document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('form');
    if (!form) return;
    const API_BASE = "https://local-business-api.onrender.com";  // Example

  
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const frm = new FormData(form);
      const payload = {
        name: frm.get('name'),
        phone: frm.get('phone'),
        message: frm.get('notes') || frm.get('message')
      };
  
      try {
        const res = await submitContact(API_BASE, payload);
        alert(res.message || 'Thanks — message sent');
        form.reset();
      } catch (err) {
        alert('Error: ' + (err.message || err));
      }
    });
  });
  