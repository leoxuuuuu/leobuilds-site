const get = (id) => document.getElementById(id);
const workspace = get('workbench');
const stage = get('stage');
const details = get('details');
const markers = get('markers');
const back = get('back');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const sceneRevision = document.querySelector('meta[name="workbench-compressed"]')?.content;
const asset = (path) => {
  const embedded = globalThis.workbenchAsset?.(path);
  if (embedded) return embedded;
  const url = new URL(path, document.baseURI);
  if (sceneRevision && /^\.\/(?:assets\/(?:view-|workshop\.|hotspots\.json|cameras\.json)|src\/local-scene\.js|projects\.json|employers\.json)/.test(path)) {
    url.searchParams.set('v',sceneRevision);
  }
  return url.href;
};
const requests = ['./projects.json', './assets/hotspots.json'].map(async (path) => {
  const response = await fetch(asset(path));
  if (!response.ok) throw new Error('Unable to load ' + path);
  return response.json();
});
// Optional employer view: leobuilds.ca/?for=<company> emphasises the listed projects. Nothing here is counted or sent anywhere.
const employerCode = (() => { try { return (new URLSearchParams(location.search).get('for') || '').trim().toLowerCase(); } catch { return ''; } })();
const employerRequest = employerCode
  ? fetch(asset('./employers.json')).then((r) => (r.ok ? r.json() : {})).catch(() => ({}))
  : Promise.resolve({});

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function button(text, className, action) {
  const node = el('button', text, className);
  node.type = 'button';
  node.addEventListener('click', action);
  return node;
}

function link(label, url, className) {
  const node = el('a', label, className);
  node.href = asset(url);
  if (/\.(f3d|stl)$/i.test(url) || (node.href.startsWith('blob:') && url.endsWith('.pdf'))) {
    node.download = url.split('/').at(-1);
    return node;
  }
  node.target = '_blank';
  node.rel = 'noopener noreferrer';
  return node;
}

let highlightPhrases = [];
function paragraph(text, className) {
  const node = el('p', '', className);
  const phrases = highlightPhrases.filter(Boolean);
  if (!phrases.length) { node.textContent = text; return node; }
  const lower = text.toLowerCase();
  const ranges = [];
  for (const phrase of phrases) {
    let at = lower.indexOf(phrase.toLowerCase());
    while (at >= 0) {
      if (!ranges.some(([a, b]) => at < b && at + phrase.length > a)) ranges.push([at, at + phrase.length]);
      at = lower.indexOf(phrase.toLowerCase(), at + phrase.length);
    }
  }
  ranges.sort((a, b) => a[0] - b[0]);
  let last = 0;
  for (const [a, b] of ranges) {
    if (a > last) node.append(text.slice(last, a));
    node.append(el('mark', text.slice(a, b), 'employer-mark'));
    last = b;
  }
  if (last < text.length) node.append(text.slice(last));
  return node;
}

function imageOrVideo(item) {
  const frame = el('figure');
  const node = el(item.type === 'video' ? 'video' : 'img');
  node.src = asset(item.src);
  if (item.type === 'video') {
    node.controls = true;
    node.playsInline = true;
    node.preload = 'none';
    node.setAttribute('aria-label', item.caption);
    if (item.poster) node.poster = asset(item.poster);
  } else {
    node.loading = 'lazy';
    node.addEventListener('load',()=>{node.dataset.ready='true';},{once:true});
    node.alt = item.caption;
  }
  if(item.enlarge && item.type!=='video'){
    const open=button('','image-link',()=>{
      get('large-image').src=node.src; get('large-image').alt=item.caption;
      get('image-caption').textContent=item.caption; const dialog=get('image-viewer');dialog.classList.remove('full-size');get('image-scale').textContent='Actual size';get('image-scale').setAttribute('aria-pressed','false');dialog.showModal();
    });
    open.setAttribute('aria-label','Enlarge image. '+item.caption);
    open.append(node);frame.append(open);
  }else frame.append(node);
  frame.append(el('figcaption', item.caption));
  return frame;
}

async function boot() {
  const [{projects, profile}, layout] = await Promise.all(requests);
  const employers = await employerRequest;
  const employer = employerCode ? Object.entries(employers ?? {}).find(([key]) => key.toLowerCase() === employerCode)?.[1] : undefined;
  const plainId = (key) => String(key).replace(/^project-/, '');
  const featured = (employer?.projects ?? []).map(plainId).filter((id) => projects.some((project) => project.id === id));
  const all = [...projects, {id: 'profile', short: 'Laptop', title: profile.name}];
  const byId = new Map(all.map((project) => [project.id, project]));
  const pinNodes = new Map();
  const stationNodes = new Map();
  const compact=matchMedia('(max-width: 740px)');
  const viewport=get('viewport');
  const image=get('workshop-image');
  const labelControl=get('labels');
  let savedScroll=0;
  let labels=true;
  const titles={ftc:'Spartan Apex',marker:'Refillable marker',stem:'STEM Racing',analyzer:'DC analyzer',motiontrack:'MotionTrack',printer:'FDM printer',bike:'Stealth e-bike',livery:'737 livery',uwasic:'UWASIC',profile:'About me',cpr:'First aid & CPR'};
  const menu=get('projects'),toggle=get('project-toggle'),ambient=get('ambience');
  const contact=get('contact');
  if(profile.contact){contact.href='mailto:'+profile.contact;contact.hidden=false;}
  const dialog=get('image-viewer');
  get('image-scale').addEventListener('click',()=>{
    const full=dialog.classList.toggle('full-size');
    get('image-scale').textContent=full?'Fit image':'Actual size';
    get('image-scale').setAttribute('aria-pressed',String(full));
  });
  dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
  let paused=false;
  function showMenu(open,focus=false){
    menu.hidden=!open;toggle.setAttribute('aria-expanded',String(open));
    if(focus)(open?menu.querySelector('.project-row'):toggle)?.focus({preventScroll:true});
  }
  toggle.addEventListener('click',()=>showMenu(menu.hidden,true));
  get('close-projects').addEventListener('click',()=>showMenu(false,true));
  document.addEventListener('pointerdown',event=>{
    if(!menu.hidden && !menu.contains(event.target) && !toggle.contains(event.target))showMenu(false);
  });
  function syncMotion(){
    ambient.hidden=!viewer || reduced.matches;
    ambient.textContent=paused?'Resume motion':'Pause motion';
    ambient.setAttribute('aria-pressed',String(paused));
    viewer?.setPaused(paused);syncPrintControl();
  }
  ambient.addEventListener('click',()=>{paused=!paused;syncMotion();});
  reduced.addEventListener('change',syncMotion);
  function toolbar() {
    get('hint').textContent=selected ? 'Station detail' : compact.matches ? 'Swipe along the bench · tap a build' : viewer ? 'Drag to look around · select a build' : 'Select a build';
    get('reset-view').hidden=!viewer || Boolean(selected) || compact.matches;
  }
  function fallbackPhoto(){
    const source = selected === 'analyzer' && variant === 'pcb' ? 'pcb' : (selected && !byId.get(selected)?.listOnly ? selected : 'wide');
    image.src=asset('./assets/view-'+source+'.jpg');
    image.alt=selected ? titles[selected]+' in the workshop' : 'The Aries robot on the floor beside the CNC, electronics benches, model aircraft, printer and e-bike.';
    image.style.objectFit=selected?'cover':'fill';
  }
  labelControl.addEventListener('click',()=>{
    labels=!labels;
    workspace.classList.toggle('labels-off',!labels);
    labelControl.textContent=labels?'Labels on':'Labels off';
    labelControl.setAttribute('aria-pressed',String(labels));
  });
  get('reset-view').addEventListener('click',()=>viewer?.focus(undefined));
  compact.addEventListener('change',toolbar);
  let selected;
  let viewer;
  let returningFocus;
  let variant = 'breadboard';
  let retry;

  function fallbackMarkers() {
    if (viewer) return;
    const w = stage.clientWidth;
    const h = stage.clientHeight;
    const iw = w;
    const ih = w*9/16;
    if (!selected) {
      image.style.height=(w*.75)+'px';
      image.style.top=((h-w*.75)/2)+'px';
    } else { image.style.height='100%'; image.style.top='0'; }
    for (const [id, node] of pinNodes) {
      const [x,y] = layout[id];
      node.style.left = ((w - iw)/2 + iw*x/100) + 'px';
      node.style.top = ((h - ih)/2 + ih*y/100) + 'px';
      node.hidden = false;
    }
  }
  new ResizeObserver(fallbackMarkers).observe(stage);

  function section(title, body) {
    if (!body) return;
    details.append(el('h3', title));
    for (const part of body.split(/\n\s*\n/)) details.append(paragraph(part.trim()));
  }

  function showSections(sections) {
    for (const {title,body,media} of sections ?? []) {
      section(title, body);
      if (media?.length) {
        const gallery = el('div', '', 'evidence');
        for (const item of media) gallery.append(imageOrVideo(item));
        details.append(gallery);
      }
    }
  }

  function showLinks(items) {
    if (!items?.length) return;
    const box = el('div', '', 'detail-links');
    for (const {label,url} of items) box.append(link(label, url, 'pill'));
    details.append(box);
  }

  function showProject(project) {
    details.append(paragraph(project.summary));
    if(project.id==='bike'){
      const ride=button('Watch the cyclist outside','pill',()=>{
        if(viewer && !reduced.matches && !paused){viewer.ride();ride.textContent='Replay the lakeside ride';}
        else {image.src=asset('./assets/view-trail.jpg');image.alt='A cyclist on the lakeside path.';}
      });
      ride.dataset.ride='true';
      ride.disabled=Boolean(viewer && (paused || reduced.matches));
      details.append(ride);
    }
    const leadMedia=['stem','ftc','bike','motiontrack','marker','livery','cpr'].includes(project.id) ? project.media?.[0] : null;
    if(leadMedia)details.append(imageOrVideo(leadMedia));
    section('My role', project.role);
    if(project.id==='livery'){
      const c=el('div','','inline-controls');
      const fly=button('Watch the window flyby','pill',()=>{navigate();viewer?.flyby();});
      fly.dataset.flyby='true';fly.hidden=!viewer || reduced.matches;fly.disabled=paused;
      c.append(fly);
      details.append(c);
    }

    if (project.id === 'printer') {
      const controls = el('div', '', 'inline-controls');
      const play = button('Play illustrative print pass', 'pill', () => {
        if (viewer?.print()) {
          play.textContent = 'Replay illustrative print pass';
        }
      });
      play.dataset.print = 'true';
      play.disabled = !viewer || paused || reduced.matches || !viewer.canPrint;
      controls.append(play, button('Open MotionTrack', 'pill', () => navigate(project.related)));
      details.append(controls);
      if (play.disabled) {
        const status = el('p', reduced.matches ? 'Reduced motion is on.' : 'The print-head demo is available in live 3D.');
        status.dataset.printStatus = 'true';
        details.append(status);
      }
    }
    if (project.materials?.length) {
      details.append(el('h3', 'Main components'));
      const list = el('ul', '', 'parts');
      for (const item of project.materials) list.append(el('li', item));
      details.append(list);
    }
    showLinks(project.links);
    showSections(project.sections);
    if (project.media?.length) {
      const evidence = el('div', '', 'evidence');
      function fillEvidence() {
        evidence.replaceChildren();
        for (const item of project.media) {
          if (item!==leadMedia && (!item.variant || item.variant === variant)) evidence.append(imageOrVideo(item));
        }
      }
      if (project.id === 'analyzer') {
        const controls = el('div', '', 'inline-controls');
        controls.setAttribute('role', 'group');
        controls.setAttribute('aria-label', 'Power analyzer view');
        const options = [['breadboard','Breadboard prototype'],['pcb','KiCad board']];
        for (const [id,label] of options) {
          const toggle = button(label, 'pill', () => {
            variant = id;
            viewer?.setVariant(variant);
            fallbackPhoto();
            for (const control of controls.children) control.setAttribute('aria-pressed', String(control.dataset.variant === id));
            fillEvidence();
          });
          toggle.dataset.variant = id;
          toggle.setAttribute('aria-pressed', String(variant === id));
          controls.append(toggle);
        }
        details.append(controls);
      }
      fillEvidence();
      details.append(evidence);
    }
    section('Team work', project.team);
    section('Result', project.result);
    if (project.note) details.append(el('p', project.note, 'note'));
  }

  function setActive(id, {focus = false, scroll = false} = {}) {
    if (!selected && id) savedScroll=viewport.scrollLeft;
    selected = byId.has(id) ? id : undefined;
    showMenu(false);
    details.hidden = !selected;
    back.hidden = !selected;
    workspace.classList.toggle('has-detail', Boolean(selected));
    for (const [key, node] of stationNodes) node.setAttribute('aria-pressed', String(key === selected));
    toolbar();
    fallbackPhoto();
    if (selected) { viewport.scrollLeft=0; image.style.height='100%';image.style.top='0'; }
    else { requestAnimationFrame(()=>{viewport.scrollLeft=savedScroll;fallbackMarkers();}); }
    viewer?.focus(byId.get(selected)?.listOnly ? undefined : selected);
    if (!selected) {
      details.replaceChildren();
      if (focus) {
        const node = returningFocus;
        returningFocus = undefined;
        (node && node.getClientRects().length ? node : toggle).focus({preventScroll: true});
      }
      return;
    }
    const project = byId.get(selected);
    countProject(selected);
    highlightPhrases = Object.entries(employer?.highlights ?? {}).find(([key]) => plainId(key) === selected)?.[1] ?? [];
    details.replaceChildren(el('p', project.discipline ?? 'Profile', 'eyebrow'));
    const heading = el('h2', project.title);
    heading.id = 'detail-heading';
    heading.tabIndex = -1;
    details.append(heading);
    if (selected === 'profile') {
      details.append(el('p', profile.headline), el('p', profile.summary));
      showLinks(profile.links);
      showSections(profile.sections);
      details.append(button('View my first aid and CPR certificate', 'pill', () => navigate('cpr')));
    } else {
      showProject(project);
    }
    details.scrollTop = 0;

    if (focus) heading.focus({preventScroll: true});
  }

  function navigate(id, opener, scroll = false) {
    if (opener) returningFocus = opener;
    history.pushState({}, '', id ? '#project-' + id : '#workbench');
    setActive(id, {focus: true, scroll});
  }

  for (const project of all) {
    if (project.listOnly) {
      // Projects without a station in the room only appear in the Projects menu.
      const row = el('a', '', 'project-row');
      row.href = '#project-' + project.id;
      const title = el('div');
      title.append(el('h3', project.title), el('small', project.discipline));
      row.append(title);
      row.addEventListener('click', (event) => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        navigate(project.id, toggle);
      });
      get('project-list').append(row);
      continue;
    }
    const name = project.id === 'profile' ? 'Laptop and profile links' : project.short;
    const pin = button('', 'marker', (event) => navigate(project.id, event.currentTarget));
    pin.setAttribute('aria-label', 'Open ' + name);
    pin.dataset.id=project.id;
    if (project.id==='uwasic') pin.dataset.minor='true';
    pin.append(el('span', titles[project.id]));
    markers.append(pin);
    pinNodes.set(project.id, pin);
    const station = button('', 'station-button', (event) => navigate(project.id, event.currentTarget));
    station.dataset.station = project.id;
    station.textContent=titles[project.id];
    station.setAttribute('aria-pressed', 'false');
    get('station-list').append(station);
    stationNodes.set(project.id, station);
    if (project.id === 'profile') continue;

    const row = el('a', '', 'project-row');
    row.href = '#project-' + project.id;
    const title = el('div');
    title.append(el('h3', project.title), el('small', project.discipline));
    row.append(title);
    row.addEventListener('click', (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      navigate(project.id, toggle);
    });
    get('project-list').append(row);
  }
  if (featured.length) {
    workspace.classList.add('employer-view');
    const list = get('project-list');
    for (const id of [...featured].reverse()) {
      const row = list.querySelector('a[href="#project-' + id + '"]');
      if (row) { row.classList.add('featured'); list.prepend(row); }
      pinNodes.get(id)?.classList.add('featured');
      const station = stationNodes.get(id);
      if (station) { station.classList.add('featured'); get('station-list').prepend(station); }
    }
  }
  if (employer?.note) {
    // Note card: the employer's note, then one row per marked project with its own photo.
    const note = el('aside', '', 'employer-note');
    note.setAttribute('aria-label', 'Note for this visit');
    const code = Object.keys(employers).find((key) => key.toLowerCase() === employerCode);
    const head = el('div', '', 'employer-head');
    const close = button('Close', 'employer-close', () => { note.remove(); toggle.focus({preventScroll: true}); });
    close.setAttribute('aria-label', 'Close note');
    head.append(el('h2', 'For ' + (employer.name || code)), close);
    note.append(head, el('p', employer.note.replace(/(\w)-(\w)/g, '$1\u2011$2'), 'employer-text'));
    if (featured.length) {
      const list = el('div', '', 'employer-links');
      for (const id of featured) {
        const project = byId.get(id);
        const open = el('a', '', 'employer-link');
        open.href = '#project-' + id;
        open.addEventListener('click', (event) => { event.preventDefault(); navigate(id, open); });
        const photo = project.thumb || project.media?.find((item) => item.type !== 'video')?.src;
        if (photo) {
          const img = el('img');
          img.src = asset(photo); img.alt = ''; img.loading = 'lazy'; img.width = 54; img.height = 54;
          open.append(img);
        }
        const words = el('div');
        words.append(el('span', project.title), el('small', project.discipline));
        open.append(words);
        list.append(open);
      }
      note.append(list);
    }
    document.querySelector('.working-area').append(note);
  }
  const syncHash = () => {
    if(location.hash==='#projects'){showMenu(true,true);return;}
    const match = location.hash.match(/^#project-([a-z]+)$/);
    setActive(match?.[1], {scroll: Boolean(match)});
  };
  window.addEventListener('popstate', syncHash);
  window.addEventListener('hashchange', syncHash);
  back.addEventListener('click', () => navigate());
  document.addEventListener('keydown', (event) => {
    if(event.key!=='Escape' || dialog.open)return;
    if(!menu.hidden){showMenu(false,true);return;}
    if(selected && !document.fullscreenElement)navigate();
  });
  function syncPrintControl() {
    const ride=details.querySelector('[data-ride]');
    if(ride){ride.disabled=Boolean(viewer && (paused || reduced.matches));}
    const fly=details.querySelector('[data-flyby]');
    if(fly){fly.hidden=!viewer || reduced.matches;fly.disabled=paused;}
    const play = details.querySelector('[data-print]');
    if (!play) return;
    play.disabled = !viewer || paused || reduced.matches || !viewer.canPrint;
    const status = details.querySelector('[data-print-status]');
    if (status) status.hidden = !play.disabled;
  }
  reduced.addEventListener('change', syncPrintControl);
  fallbackMarkers();
  syncHash();
  const openFirst = employer?.openFirst ? plainId(employer.openFirst) : '';
  if (openFirst && !selected && !location.hash && byId.has(openFirst)) navigate(openFirst);

  async function start3D() {
    if (viewer || retry || new URLSearchParams(location.search).has('still')) return;
    retry = true;
    get('mode-label').textContent = 'Preview · loading 3D';
    try {
      const options = {
        mount: get('canvas-mount'),
        pinNodes,
        resolveAsset:asset,
        path: asset('./assets/workshop.glb'),
        compressedPath: sceneRevision ? asset('./assets/workshop.glb.gz') : undefined,
        choose: (id) => navigate(id, stationNodes.get(id)),
        unavailable() {
          viewer = undefined;
          syncMotion();
          workspace.classList.remove('live');
          get('mode-label').textContent = 'Workshop preview';
          fallbackPhoto(); fallbackMarkers(); toolbar();
          syncPrintControl();
        },
        reduced
      };
      if (document.querySelector('meta[name=offline-workbench]')) {
        const renderer = sceneRevision ? import(asset('./src/local-scene.js')) : undefined;
        const {createScene} = globalThis.workbenchRenderer ?? await (renderer ?? import('./local-scene.js'));
        viewer = await createScene(options);
      } else {
        try {
          const {createScene} = await import('./three-scene.js');
          viewer = await createScene(options);
        } catch {
          const {createScene} = await import('./local-scene.js');
          viewer = await createScene(options);
        }
      }
      workspace.classList.add('live');
      get('mode-label').textContent = 'Live 3D';
      toolbar();
      syncMotion();
      viewer.setVariant(variant);
      viewer.focus(byId.get(selected)?.listOnly ? undefined : selected, true);
      syncPrintControl();
    } catch (error) {
      get('mode-label').textContent = 'Workshop preview';
      fallbackPhoto(); fallbackMarkers(); toolbar();
      console.info('Using the workshop render:', error.message);
    } finally {
      retry = false;
    }
  }
  requestAnimationFrame(() => requestAnimationFrame(start3D));
}

// Anonymous visit counts: one visit per tab session after the visitor first moves, taps, scrolls or types,
// plus which projects get opened. The counter on leobuilds.ca keeps only daily totals. See privacy.html.
const counting = (() => { try { return /^(www\.)?leobuilds\.ca$/.test(location.hostname) && !navigator.webdriver; } catch { return false; } })();
function report(data) {
  try { navigator.sendBeacon?.('/api/visit', new Blob([JSON.stringify(data)], {type: 'text/plain'})); } catch {}
}
function referrerSource() {
  try {
    if (!document.referrer) return 'direct';
    const host = new URL(document.referrer).hostname.replace(/^www\./, '');
    if (/leobuilds\.(ca|pages\.dev)$/.test(host)) return 'direct';
    const known = {linkedin:'linkedin', github:'github', google:'google', bing:'bing', duckduckgo:'duckduckgo', 'uwaterloo':'uwaterloo', 'youtube':'youtube', 'instagram':'instagram', 'facebook':'facebook', 'reddit':'reddit'};
    for (const [part, name] of Object.entries(known)) if (host.includes(part)) return name;
    if (host === 'lnkd.in') return 'linkedin';
    return 'other';
  } catch { return 'other'; }
}
function deviceType() {
  const coarse = matchMedia('(pointer: coarse)').matches, wide = Math.max(screen.width, screen.height);
  return coarse ? (wide >= 900 ? 'tablet' : 'phone') : 'desktop';
}
let visitCounted = false;
const pendingProjects = new Set();
function countProject(id) {
  if (!counting || !id) return;
  try {
    if (sessionStorage.getItem('project-' + id)) return;
    if (!visitCounted) { pendingProjects.add(id); return; }
    sessionStorage.setItem('project-' + id, '1');
    report({project: id});
  } catch {}
}
try {
  if (counting) {
    visitCounted = Boolean(sessionStorage.getItem('counted'));
    const events = ['pointermove','pointerdown','touchstart','keydown','wheel','scroll'];
    const count = () => {
      events.forEach((name) => removeEventListener(name, count, true));
      if (!sessionStorage.getItem('counted')) {
        sessionStorage.setItem('counted', '1');
        report({visit: true, ref: referrerSource(), device: deviceType()});
      }
      visitCounted = true;
      for (const id of pendingProjects) countProject(id);
      pendingProjects.clear();
    };
    if (!visitCounted) events.forEach((name) => addEventListener(name, count, {capture: true, passive: true}));
  }
} catch {}

boot().catch((error) => {
  get('mode-label').textContent = 'Workshop preview';
  get('hint').textContent = 'Project data could not load.';
  console.error(error);
});
