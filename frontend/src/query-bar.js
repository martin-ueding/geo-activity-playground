const KEY_PATTERN = /^([A-Za-z_]+):(.*)$/s;
const NEEDS_QUOTES = /[\s,"]/;
const NEEDS_QUOTES_SINGLE = /[\s"]/;

function splitOutsideQuotes(text, isSeparator) {
  const parts = [];
  let current = "";
  let inQuotes = false;
  for (const ch of text) {
    if (ch === '"') {
      inQuotes = !inQuotes;
      current += ch;
    } else if (!inQuotes && isSeparator(ch)) {
      parts.push(current);
      current = "";
    } else {
      current += ch;
    }
  }
  parts.push(current);
  return parts;
}

export function tokenize(text) {
  return splitOutsideQuotes(text, (ch) => /\s/.test(ch)).filter((t) => t);
}

function unquote(value) {
  return value.replaceAll('"', "");
}

function quote(value, multiple = true) {
  return value === "" || (multiple ? NEEDS_QUOTES : NEEDS_QUOTES_SINGLE).test(value)
    ? `"${value.replaceAll('"', "")}"`
    : value;
}

function hasBalancedQuotes(text) {
  return (text.match(/"/g) ?? []).length % 2 === 0;
}

function splitValues(raw, predicate) {
  const parts = predicate?.multiple === false
    ? [raw]
    : splitOutsideQuotes(raw, (ch) => ch === ",");
  return parts.map(unquote);
}

export function parseTerm(token, lookup) {
  const negated = token.startsWith("-");
  const rest = negated ? token.slice(1) : token;
  const match = rest.match(KEY_PATTERN);
  if (!match) {
    return { negated, key: "name", values: [unquote(rest)].filter((v) => v) };
  }
  const predicate = lookup(match[1]);
  return {
    negated,
    key: predicate?.key ?? match[1].toLowerCase(),
    values: splitValues(match[2], predicate).filter((v) => v),
  };
}

export function renderTerm(term, lookup) {
  const multiple = lookup(term.key)?.multiple ?? true;
  const values = term.values.map((v) => quote(v, multiple)).join(",");
  return `${term.negated ? "-" : ""}${term.key}:${values}`;
}

export function parseQuery(text, lookup) {
  return tokenize(text)
    .map((token) => parseTerm(token, lookup))
    .filter((term) => term.values.length);
}

export function renderQuery(terms, lookup) {
  return terms.map((term) => renderTerm(term, lookup)).join(" ");
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

export function initQueryBar({ bar, text, form, predicates, suggestUrl, strings }) {
  const byKey = new Map();
  for (const predicate of predicates) {
    for (const name of [predicate.key, ...predicate.aliases]) {
      byKey.set(name, predicate);
    }
  }
  const lookup = (key) => byKey.get(key.toLowerCase());

  let terms = parseQuery(text.value, lookup);
  let items = [];
  let activeIndex = -1;
  let requestCounter = 0;
  const suggestionCache = new Map();

  bar.classList.add("query-bar");
  const field = element("div", "query-bar-field form-control");
  const chips = element("div", "query-bar-chips");
  const input = element("input", "query-bar-input");
  input.type = "text";
  input.autocomplete = "off";
  input.spellcheck = false;
  input.placeholder = strings.placeholder;
  input.setAttribute("aria-label", strings.addFilter);
  const menu = element("div", "query-bar-menu dropdown-menu");
  menu.hidden = true;
  field.append(chips, input);
  bar.append(field, menu);

  function syncText() {
    text.value = renderQuery(terms, lookup);
  }

  function renderChips() {
    chips.replaceChildren(
      ...terms.map((term, index) => {
        const predicate = byKey.get(term.key);
        const chip = element("span", "query-chip");
        chip.classList.toggle("query-chip-negated", term.negated);
        chip.classList.toggle("query-chip-unknown", !predicate);
        chip.title = predicate ? predicate.hint : strings.unknownFilter;

        const body = element("button", "query-chip-body");
        body.type = "button";
        if (term.negated) body.append(element("span", "query-chip-not", strings.exclude), " ");
        body.append(
          element("span", "query-chip-key", `${predicate?.label ?? term.key}:`),
          " ",
          element("span", "query-chip-values", term.values.join(` ${strings.or} `)),
        );
        body.addEventListener("click", () => editTerm(index));

        const remove = element("button", "btn-close");
        remove.type = "button";
        remove.setAttribute("aria-label", strings.remove);
        remove.addEventListener("click", (event) => {
          event.stopPropagation();
          terms.splice(index, 1);
          update();
        });

        chip.append(body, remove);
        return chip;
      }),
    );
  }

  function update() {
    renderChips();
    syncText();
  }

  function commit(term) {
    if (!term.values.length) return;
    terms.push(term);
    input.value = "";
    update();
    refreshMenu();
  }

  function editTerm(index) {
    const [term] = terms.splice(index, 1);
    update();
    input.value = renderTerm(term, lookup);
    input.focus();
    refreshMenu();
  }

  function analyzeDraft() {
    const draft = input.value;
    const negated = draft.startsWith("-");
    const rest = negated ? draft.slice(1) : draft;
    const match = rest.match(KEY_PATTERN);
    if (!match) {
      return { mode: "key", negated, text: rest.trim() };
    }
    const predicate = lookup(match[1]);
    const parts = splitValues(match[2], predicate);
    return {
      mode: "value",
      negated,
      key: predicate?.key ?? match[1].toLowerCase(),
      predicate,
      done: parts.slice(0, -1).filter((v) => v),
      current: parts.at(-1),
    };
  }

  function showMenu(entries, preselect) {
    items = entries.filter((entry) => entry.select);
    activeIndex = preselect && items.length ? 0 : -1;
    for (const item of items) item.node.addEventListener("click", item.select);
    menu.replaceChildren(...entries.map((entry) => entry.node));
    menu.hidden = entries.length === 0;
    highlight();
  }

  function highlight() {
    items.forEach((item, index) => item.node.classList.toggle("active", index === activeIndex));
    items[activeIndex]?.node.scrollIntoView({ block: "nearest" });
  }

  function menuItem(primary, secondary, badge) {
    const node = element("button", "dropdown-item query-bar-item");
    node.type = "button";
    const line = element("div", "query-bar-item-line");
    line.append(primary);
    if (badge !== undefined && badge !== null) {
      line.append(element("span", "badge text-bg-secondary rounded-pill", String(badge)));
    }
    node.append(line);
    if (secondary) node.append(element("div", "query-bar-item-hint", secondary));
    return node;
  }

  function keyMenu(draft) {
    const needle = draft.text.toLowerCase();
    const entries = [];
    if (draft.text) {
      entries.push({
        node: menuItem(strings.nameContains.replace("{text}", draft.text)),
        select: () => commit({ negated: draft.negated, key: "name", values: [draft.text] }),
      });
    }
    let category = null;
    for (const predicate of predicates) {
      if (draft.negated && !predicate.negatable) continue;
      const haystack = [predicate.key, ...predicate.aliases, predicate.label.toLowerCase()];
      if (needle && !haystack.some((s) => s.includes(needle))) continue;
      if (predicate.category !== category) {
        category = predicate.category;
        entries.push({ node: element("h6", "dropdown-header", predicate.categoryLabel) });
      }
      const primary = element("span");
      primary.append(predicate.label, " ", element("code", "query-bar-key", `${predicate.key}:`));
      entries.push({
        node: menuItem(primary, predicate.hint),
        select: () => {
          input.value = `${draft.negated ? "-" : ""}${predicate.key}:`;
          input.focus();
          refreshMenu();
        },
      });
    }
    showMenu(entries, Boolean(draft.text));
  }

  function valueMenu(draft, suggestions) {
    const entries = [];
    const header = element("h6", "dropdown-header", draft.predicate?.label ?? strings.unknownFilter);
    entries.push({ node: header });
    if (draft.predicate) {
      entries.push({ node: element("div", "query-bar-item-hint px-3 pb-2", draft.predicate.hint) });
    }
    const commitValue = (value) =>
      commit({ negated: draft.negated, key: draft.key, values: [...draft.done, value] });
    const remaining = suggestions.filter((s) => !draft.done.includes(s.value));
    if (draft.current && !remaining.some((s) => s.value === draft.current)) {
      entries.push({
        node: menuItem(element("code", "query-bar-key", quote(draft.current, draft.predicate?.multiple))),
        select: () => commitValue(draft.current),
      });
    }
    for (const suggestion of remaining) {
      const primary = element("span");
      primary.append(suggestion.label);
      if (suggestion.label !== suggestion.value) {
        primary.append(" ", element("code", "query-bar-key", quote(suggestion.value, draft.predicate?.multiple)));
      }
      entries.push({
        node: menuItem(primary, null, suggestion.count),
        select: () => commitValue(suggestion.value),
      });
    }
    if (!remaining.length && draft.current) {
      entries.push({ node: element("div", "query-bar-item-hint px-3 py-1", strings.noSuggestions) });
    }
    showMenu(entries, true);
  }

  async function fetchSuggestions(key, prefix) {
    const cacheKey = `${key}\u0000${prefix}`;
    if (!suggestionCache.has(cacheKey)) {
      const url = new URL(suggestUrl, window.location.href);
      url.search = new URLSearchParams({ key, prefix }).toString();
      suggestionCache.set(
        cacheKey,
        fetch(url).then((response) => (response.ok ? response.json() : [])),
      );
    }
    return suggestionCache.get(cacheKey);
  }

  async function refreshMenu() {
    const draft = analyzeDraft();
    const request = ++requestCounter;
    if (draft.mode === "key") {
      keyMenu(draft);
      return;
    }
    valueMenu(draft, []);
    if (!draft.predicate) return;
    const suggestions = await fetchSuggestions(draft.predicate.key, draft.current);
    if (request === requestCounter) {
      valueMenu(draft, suggestions);
    }
  }

  function closeMenu() {
    menu.hidden = true;
    items = [];
    activeIndex = -1;
  }

  function isCompleteTerm(token) {
    const rest = token.startsWith("-") ? token.slice(1) : token;
    const match = rest.match(KEY_PATTERN);
    return match && match[2] && hasBalancedQuotes(match[2]);
  }

  function commitCompleteTokens() {
    let value = input.value;
    while (true) {
      const [head, ...tail] = splitOutsideQuotes(value, (ch) => /\s/.test(ch));
      if (!tail.length || !isCompleteTerm(head)) break;
      terms.push(parseTerm(head, lookup));
      value = tail.join(" ").trimStart();
    }
    if (value !== input.value) {
      input.value = value;
      update();
    }
  }

  input.addEventListener("input", () => {
    commitCompleteTokens();
    refreshMenu();
  });

  input.addEventListener("paste", (event) => {
    const pasted = event.clipboardData.getData("text");
    if (!/\s/.test(pasted.trim())) return;
    event.preventDefault();
    terms.push(...parseQuery(input.value + pasted, lookup));
    input.value = "";
    update();
    refreshMenu();
  });

  menu.addEventListener("mousedown", (event) => event.preventDefault());
  input.addEventListener("focus", refreshMenu);
  input.addEventListener("blur", closeMenu);
  field.addEventListener("click", (event) => {
    if (event.target === field || event.target === chips) input.focus();
  });

  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      if (menu.hidden) {
        refreshMenu();
      } else if (items.length) {
        const step = event.key === "ArrowDown" ? 1 : -1;
        activeIndex = (activeIndex + step + items.length) % items.length;
        highlight();
      }
      event.preventDefault();
    } else if (event.key === "Enter" || event.key === "Tab") {
      if (!menu.hidden && items[activeIndex]) {
        event.preventDefault();
        items[activeIndex].select();
      } else if (event.key === "Enter" && input.value.trim()) {
        event.preventDefault();
        commit(parseTerm(input.value.trim(), lookup));
      }
    } else if (event.key === "Escape") {
      closeMenu();
    } else if (event.key === "Backspace" && input.value === "" && terms.length) {
      event.preventDefault();
      editTerm(terms.length - 1);
    }
  });

  text.addEventListener("input", () => {
    terms = parseQuery(text.value, lookup);
    renderChips();
  });
  text.addEventListener("change", syncText);

  form.addEventListener("submit", () => {
    if (input.value.trim()) {
      terms.push(...parseQuery(input.value, lookup));
      input.value = "";
    }
    syncText();
  });

  if (form.method === "get") {
    form.addEventListener("formdata", ({ formData }) => {
      for (const [key, value] of [...formData]) {
        if (value === "") formData.delete(key);
      }
    });
  }

  update();
}
