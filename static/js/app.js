(() => {
  const $ = id => document.getElementById(id);
  const icon = name => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-${name}"/></svg>`;
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  // ---------- Every page ----------
  document.querySelectorAll('[data-theme-toggle]').forEach(button => button.addEventListener('click', () => {
    const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = localStorage.uiTheme = theme;
  }));

  document.querySelectorAll('[data-reveal]').forEach(button => button.addEventListener('click', () => {
    const input = $(button.dataset.reveal);
    const show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    button.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
  }));

  document.querySelectorAll('form[data-busy]').forEach(form => form.addEventListener('submit', () => {
    const button = form.querySelector('.btn.primary');
    button.disabled = true;
    button.textContent = form.dataset.busy;
  }));
  // Coming back with the browser's Back button must not leave the form disabled
  addEventListener('pageshow', e => { if (e.persisted) location.reload(); });

  if ($('confirmPassword')) {
    const check = () => $('confirmPassword').setCustomValidity(
      $('password').value === $('confirmPassword').value ? '' : 'Passwords do not match');
    $('password').addEventListener('input', check);
    $('confirmPassword').addEventListener('input', check);
  }

  // ---------- Shared helpers ----------
  let lang = localStorage.lang || 'en';

  async function send(url, options) {
    let response, data;
    try {
      response = await fetch(url, options);
      if (response.status === 413) data = { error: 'This file is too large. Please use one under 4 MB.' };
      else data = await response.json();
    } catch {
      throw new Error('The server could not be reached. Check that the app is running and try again.');
    }
    if (response.status === 401) location.href = '/login';
    const failure = data.error || (/^Error: /.test(data.reply || '') && data.reply.slice(7));
    if (failure) throw new Error(failure);
    return data;
  }
  const sendJSON = (url, body) => send(url, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
  });
  const sendFile = (url, field, file) => {
    const body = new FormData();
    body.append(field, file);
    return send(url, { method: 'POST', body });
  };

  let speakingButton = null;
  function stopSpeaking() {
    speechSynthesis.cancel();
    speakingButton?.classList.remove('on');
    speakingButton = null;
  }
  function speak(text, button) {
    const wasThis = speakingButton === button;
    stopSpeaking();
    if (wasThis) return;
    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = /[\u0900-\u097f]/.test(text) ? (lang === 'mr' ? 'mr-IN' : 'hi-IN') : 'en-IN';
    speech.onend = () => { if (speakingButton === button) stopSpeaking(); };
    speakingButton = button;
    button.classList.add('on');
    speechSynthesis.speak(speech);
  }

  function addMessage(thread, text, kind) {
    const message = el('div', `msg ${kind}`);
    message.append(el('div', 'msg-text', text));
    if (kind === 'bot') {
      const tools = el('div', 'msg-tools');
      const listen = el('button', 'icon-btn');
      listen.type = 'button';
      listen.innerHTML = icon('sound');
      listen.setAttribute('aria-label', 'Read aloud');
      listen.addEventListener('click', () => speak(text, listen));
      const copy = el('button', 'icon-btn');
      copy.type = 'button';
      copy.innerHTML = icon('copy');
      copy.setAttribute('aria-label', 'Copy');
      copy.addEventListener('click', async () => {
        await navigator.clipboard.writeText(text);
        copy.innerHTML = icon('check');
        setTimeout(() => { copy.innerHTML = icon('copy'); }, 1500);
      });
      tools.append(listen, copy);
      message.append(tools);
    }
    thread.append(message);
    message.scrollIntoView({ block: kind === 'user' ? 'end' : 'nearest' });
    return message;
  }

  function addWaiting(thread) {
    const message = el('div', 'msg bot');
    message.innerHTML = '<div class="dots" role="status" aria-label="Writing a reply"><i></i><i></i><i></i></div>';
    thread.append(message);
    message.scrollIntoView({ block: 'end' });
    return message;
  }

  // Shows the question, waits for the answer, then shows the answer or the error
  async function converse(thread, question, request) {
    addMessage(thread, question, 'user');
    const waiting = addWaiting(thread);
    try {
      const answer = await request();
      if (waiting.isConnected) addMessage(thread, answer, 'bot');
    } catch (err) {
      if (waiting.isConnected) addMessage(thread, err.message, 'bot bad');
    }
    waiting.remove();
  }

  // Enter sends, Shift+Enter adds a line. Enter that only confirms a Hindi or
  // Marathi keyboard suggestion does neither.
  function setUpComposer(form, input) {
    const resize = () => { input.style.height = ''; if (input.value) input.style.height = `${input.scrollHeight + 1}px`; };
    input.addEventListener('input', resize);
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); form.requestSubmit(); }
    });
    return resize;
  }

  function fillAsks(container, questions, onPick) {
    container.replaceChildren(...questions.map(question => {
      const button = el('button', '', question);
      button.type = 'button';
      button.addEventListener('click', () => onPick(question));
      return button;
    }));
  }

  function setUpDrop(target, input) {
    ['dragenter', 'dragover'].forEach(type => target.addEventListener(type, e => { e.preventDefault(); target.classList.add('over'); }));
    ['dragleave', 'drop'].forEach(type => target.addEventListener(type, () => target.classList.remove('over')));
    target.addEventListener('drop', e => {
      e.preventDefault();
      if (input.disabled || !e.dataTransfer.files.length) return;
      input.files = e.dataTransfer.files;
      input.dispatchEvent(new Event('change'));
    });
  }

  // ---------- Report questions ----------
  if ($('askForm')) {
    const input = $('questionInput'), button = $('askForm').querySelector('.send'), thread = $('reportThread');
    let reportText = '';
    const resize = setUpComposer($('askForm'), input);
    const setReady = ready => {
      input.disabled = button.disabled = !ready;
      input.placeholder = ready ? 'Ask about this report' : 'Add a report first';
      $('reportAsks').hidden = !ready;
    };
    const ask = async question => {
      if (!question || button.disabled) return;
      $('reportAsks').hidden = true;
      button.disabled = true;
      await converse(thread, question, async () => (await sendJSON('/ask', { question, document: reportText })).answer);
      button.disabled = input.disabled;
    };
    fillAsks($('reportAsks'), ['Summarise this report in simple words', 'Which results are outside the normal range?', 'What should I ask my doctor?'], ask);
    $('askForm').addEventListener('submit', e => {
      e.preventDefault();
      if (button.disabled || !input.value.trim()) return;
      const question = input.value.trim();
      input.value = '';
      resize();
      ask(question);
    });
    setUpDrop($('pdfDrop'), $('pdfUpload'));
    $('pdfUpload').addEventListener('change', async () => {
      const file = $('pdfUpload').files[0];
      if (!file) return;
      thread.querySelectorAll('.msg').forEach(message => message.remove());
      setReady(false);
      $('pdfError').hidden = $('pdfDrop').hidden = true;
      $('pdfInfo').hidden = false;
      $('pdfName').textContent = file.name;
      $('pdfStatus').textContent = 'Reading the report…';
      try {
        reportText = (await sendFile('/upload-pdf', 'pdf', file)).text || '';
        $('pdfStatus').textContent = 'Ready for your questions';
        setReady(true);
        if ($('askForm').offsetParent) input.focus();
      } catch (err) {
        $('pdfInfo').hidden = true;
        $('pdfDrop').hidden = $('pdfError').hidden = false;
        $('pdfError').textContent = err.message;
      }
      $('pdfUpload').value = '';
    });
  }

  if (!$('chatForm')) return;

  // ---------- Navigation ----------
  const views = ['chat', 'image', 'report'];
  function showView() {
    const current = views.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'chat';
    views.forEach(view => { $(`view-${view}`).hidden = view !== current; });
    document.querySelectorAll('.tab').forEach(tab => {
      if (tab.hash === `#${current}`) tab.setAttribute('aria-current', 'page');
      else tab.removeAttribute('aria-current');
    });
  }
  addEventListener('hashchange', showView);
  showView();

  // ---------- Chat ----------
  const words = {
    en: { hello: 'What would you like to know?', sub: 'Ask in your own words, or start with one of these.', type: 'Ask a question', listen: 'Listening…',
      asks: ['What are the warning signs of melanoma?', 'How do I treat ringworm at home?', 'When should I get a mole checked?'] },
    hi: { hello: 'आप क्या जानना चाहते हैं?', sub: 'अपने शब्दों में पूछें, या इनमें से किसी से शुरू करें।', type: 'अपना सवाल लिखें', listen: 'सुन रहे हैं…',
      asks: ['मेलेनोमा के चेतावनी संकेत क्या हैं?', 'दाद का घर पर इलाज कैसे करें?', 'तिल की जाँच कब करानी चाहिए?'] },
    mr: { hello: 'तुम्हाला काय जाणून घ्यायचे आहे?', sub: 'तुमच्या शब्दांत विचारा, किंवा यापैकी एकाने सुरुवात करा.', type: 'तुमचा प्रश्न लिहा', listen: 'ऐकत आहे…',
      asks: ['मेलेनोमाची धोक्याची लक्षणे कोणती?', 'गजकर्णावर घरी कसा उपचार करावा?', 'तीळ कधी तपासून घ्यावा?'] }
  };
  const input = $('messageInput'), sendButton = $('sendButton'), mic = $('micButton');
  const resize = setUpComposer($('chatForm'), input);
  let busy = false;

  async function chat(message) {
    if (!message || busy) return;
    busy = sendButton.disabled = true;
    $('chatEmpty').hidden = true;
    $('chatHistory').hidden = $('newChat').hidden = false;
    await converse($('chatHistory'), message, async () => (await sendJSON('/chat', { message, lang })).reply);
    busy = sendButton.disabled = false;
  }
  function setLanguage(next) {
    lang = words[next] ? next : 'en';
    localStorage.lang = lang;
    document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang));
    $('chatHello').textContent = words[lang].hello;
    $('chatSub').textContent = words[lang].sub;
    input.placeholder = words[lang].type;
    $('chatEmpty').lang = input.lang = lang;
    fillAsks($('chatAsks'), words[lang].asks, chat);
  }
  document.querySelectorAll('[data-lang]').forEach(b => b.addEventListener('click', () => setLanguage(b.dataset.lang)));
  setLanguage(lang);

  let recognition = null;
  $('chatForm').addEventListener('submit', e => {
    e.preventDefault();
    const message = input.value.trim();
    if (!message || busy) return;
    recognition?.abort();
    input.value = '';
    resize();
    chat(message);
  });
  $('newChat').addEventListener('click', () => {
    stopSpeaking();
    $('chatHistory').replaceChildren();
    $('chatHistory').hidden = $('newChat').hidden = true;
    $('chatEmpty').hidden = false;
    input.focus();
  });

  // ---------- Voice input: the browser's own speech recognition (Chrome and Edge) ----------
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const micErrors = {
    'not-allowed': 'Microphone access is blocked. Allow it in the browser address bar and try again.',
    'audio-capture': 'No microphone was found.',
    'no-speech': 'No speech was heard. Please try again.',
    'network': 'The speech service could not be reached. Check your internet connection, or use Chrome or Edge.',
    'language-not-supported': 'This browser cannot recognise the selected language.'
  };
  const showMicError = text => {
    $('chatEmpty').hidden = true;
    $('chatHistory').hidden = $('newChat').hidden = false;
    addMessage($('chatHistory'), text, 'bot bad');
  };
  mic.addEventListener('click', () => {
    if (!SpeechRecognition) return showMicError('Voice input is not supported in this browser. Please use Chrome or Edge.');
    if (recognition) return recognition.stop();
    stopSpeaking();
    const session = recognition = new SpeechRecognition();
    let sent = false;
    $('chatForm').addEventListener('submit', () => { sent = true; }, { once: true });
    session.lang = `${lang}-IN`;
    session.interimResults = true;
    session.onresult = e => {
      if (sent) return;  // late words must not refill the box after sending
      input.value = Array.from(e.results, r => r[0].transcript).join('');
      resize();
    };
    session.onerror = e => {
      if (e.error !== 'aborted') showMicError(micErrors[e.error] || `Voice input failed: ${e.error}`);
    };
    session.onend = () => {
      recognition = null;
      mic.classList.remove('mic-active');
      input.placeholder = words[lang].type;
      input.focus();
    };
    mic.classList.add('mic-active');
    input.placeholder = words[lang].listen;
    session.start();
  });

  // ---------- Skin photo ----------
  setUpDrop($('lens'), $('imageUpload'));
  let previewURL;
  $('imageUpload').addEventListener('change', async () => {
    const file = $('imageUpload').files[0];
    if (!file) return;
    const results = $('results');
    if (previewURL) URL.revokeObjectURL(previewURL);
    previewURL = URL.createObjectURL(file);
    $('preview').src = previewURL;
    $('preview').hidden = false;
    $('lensPrompt').hidden = true;
    $('lens').classList.add('busy');
    $('imageUpload').disabled = true;
    results.replaceChildren(el('h2', '', 'Checking your photo…'));
    const another = el('label', 'btn', 'Choose another photo');
    another.htmlFor = 'imageUpload';
    try {
      const data = await sendFile('/analyze', 'image', file);
      const findings = el('div', 'findings');
      data.detected_conditions.forEach(text => {
        const [, name, percent] = text.match(/^(.*) \((\d+)%\)$/) || [, text];
        const row = el('div', 'finding');
        row.append(el('span', '', name.replace(/[_-]+/g, ' ')));
        if (percent) {
          const bar = el('div', 'bar'), level = el('i');
          level.style.width = `${percent}%`;
          bar.append(level);
          row.append(el('span', '', `${percent}% match`), bar);
        }
        findings.append(row);
      });
      const marked = el('img', 'marked');
      marked.src = data.result_url;
      marked.alt = 'Your photo with the detected areas marked';
      results.replaceChildren(el('h2', '', 'Possible matches'), findings, marked,
        el('p', 'muted', 'The match shows how sure the model is, not how serious the condition is.'), another);
    } catch (err) {
      const none = err.message === 'No detections made.';
      results.replaceChildren(
        el('h2', '', none ? 'No match found' : 'The photo could not be checked'),
        el('p', none ? 'muted' : 'note bad', none
          ? "The model didn't recognise a condition it knows. That doesn't mean the skin is healthy, so see a doctor if you're worried."
          : err.message),
        another);
    }
    $('lens').classList.remove('busy');
    $('imageUpload').disabled = false;
    $('imageUpload').value = '';
  });
})();
