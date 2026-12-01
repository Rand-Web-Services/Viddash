(() => {
  const form = document.getElementById('gifForm');
  const input = document.getElementById('gifFile');
  const button = document.getElementById('gifSubmit');
  const status = document.getElementById('gifStatus');
  const result = document.getElementById('gifResult');
  const login = document.getElementById('gifLogin');
  let previewUrl;
  function clearResult() {
    result.hidden = true;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null;
    document.getElementById('gifPreview').removeAttribute('src');
  }
  input.addEventListener('change', () => { clearResult(); status.textContent = ''; });
  window.addEventListener('pagehide', clearResult);
  const size = bytes => `${(bytes / 1024).toLocaleString(undefined, {maximumFractionDigits: 1})} KB`;
  form.addEventListener('submit', async event => {
    event.preventDefault();
    clearResult();
    login.hidden = true;
    const file = input.files[0];
    if (!file) return;
    if (file.size > 25 * 1024 * 1024) {
      status.textContent = 'Choose a GIF no larger than 25 MB.';
      return;
    }
    const data = new FormData();
    data.append('file', file);
    data.append('scale', document.getElementById('gifScale').value);
    data.append('colors', document.getElementById('gifColors').value);
    button.disabled = true;
    input.disabled = true;
    status.textContent = 'Compressing your GIF…';
    try {
      const response = await fetch('/api/gif/compress', {method: 'POST', body: data});
      if (!response.ok) {
        login.hidden = response.status !== 401;
        const error = await response.json().catch(() => ({}));
        throw new Error(error.message || error.error || 'Compression failed. Please try again.');
      }
      const blob = await response.blob();
      previewUrl = URL.createObjectURL(blob);
      document.getElementById('gifPreview').src = previewUrl;
      const download = document.getElementById('gifDownload');
      download.href = previewUrl;
      download.download = `${file.name.replace(/\.gif$/i, '')}-compressed.gif`;
      const saved = Math.max(0, (1 - blob.size / file.size) * 100);
      document.getElementById('gifSizes').textContent = `${size(file.size)} → ${size(blob.size)} (${saved.toFixed(1)}% smaller)`;
      status.textContent = blob.size < file.size ? 'Compression complete.' : 'This GIF is already compact at these settings. Original returned. Try smaller dimensions or fewer colours.';
      result.hidden = false;
    } catch (error) {
      status.textContent = error.message;
    } finally {
      button.disabled = false;
      input.disabled = false;
    }
  });
})();
