// Styled terminal cells for the completion panel. The PTY renderer overlays
// these rows and restores the original cells when the menu moves or closes.
import type { SuggestionBlob } from "../runtime/model.js";
import type { ISTermPatch } from "../isterm/pty.js";
import { wcswidth } from "../utils/unicode.js";

const maxRows = 7;
const borderRows = 2;
export const panelHeight = maxRows + borderRows;
const reset = "\x1b[0m";
const background = "\x1b[48;2;31;31;31m";
const selected = "\x1b[48;2;38;79;120m";
const normal = "\x1b[38;2;225;225;225m";
const muted = "\x1b[38;2;167;167;167m";
const blue = "\x1b[38;2;117;190;255m";
const edge = "\x1b[38;2;81;81;81m";

// Metadata can include terminal control characters, e.g. in a filename.
// Only this renderer supplies styling; insertion still uses the original text.
const clean = (value: string) => value.replace(/[\x00-\x1f\x7f-\x9f\u2028-\u202e\u2066-\u2069]/gu, " ");
function fit(text: string, width: number): string {
  if (wcswidth(text) <= width) return text;
  let result = "", cells = 0;
  for (const char of text) {
    const size = wcswidth(char);
    if (cells + size >= width) break;
    result += char;
    cells += size;
  }
  return width > 0 ? result + "…" : "";
}

function highlight(label: string, query: string): string {
  const chars = [...label], needle = [...query.toLowerCase()];
  const contiguous = label.toLowerCase().indexOf(query.toLowerCase());
  let index = 0;
  return chars.map((char, position) => {
    const match = contiguous >= 0
      ? position >= contiguous && position < contiguous + needle.length
      : index < needle.length && char.toLowerCase() === needle[index];
    if (!match) return char;
    index++;
    return blue + char + normal;
  }).join("");
}

export class SuggestionPanel {
  #firstVisible = 0;
  #directoryColumn?: number;

  render(blob: SuggestionBlob | undefined, active: number, columns: number, cursorX: number, lines: number): ISTermPatch[] {
    if (!blob?.browseDirectories || !blob.suggestions.length) this.#directoryColumn = undefined;
    if (!blob?.suggestions.length || columns < 16 || lines <= borderRows) return [];
    const count = Math.min(maxRows, lines - borderRows);
    // Keep the current rows until the selection crosses a visible edge.
    const earliestStart = Math.max(0, active - count + 1);
    const latestStart = Math.min(active, Math.max(0, blob.suggestions.length - count));
    this.#firstVisible = Math.max(earliestStart, Math.min(this.#firstVisible, latestStart));
    const visible = blob.suggestions.slice(this.#firstVisible, this.#firstVisible + count);
    const items = visible.map(s => {
      const isAlias = s.aliasExpansion !== undefined;
      const hint = clean(s.aliasExpansion ?? (s.usage || s.description || ""));
      const label = clean(s.name) + (blob.browseDirectories && s.type === "folder" ? "/" : "");
      return { label, hint, isAlias, gap: hint ? (isAlias ? 2 : 1) : 0 };
    });
    const frameWidth = 4; // A border and a space on each side of the text.
    const rowWidths = items.map(i => frameWidth + wcswidth(i.label) + i.gap + wcswidth(i.hint));
    const widthLimit = items.some(i => i.isAlias) ? columns : Math.min(columns, 64);
    const desiredWidth = Math.min(widthLimit, Math.max(28, ...rowWidths));
    let x = Math.min(Math.max(0, cursorX), columns - desiredWidth);
    if (blob.browseDirectories) {
      // Let the command grow beside the cursor while the menu updates in place.
      x = Math.min(this.#directoryColumn ?? x, Math.max(0, columns - 28));
      this.#directoryColumn = x;
    }
    const width = Math.min(desiredWidth, columns - x);
    const textWidth = width - frameWidth;
    const token = blob.activeToken?.token || "";
    const query = blob.activeToken?.isPath ? token.split("/").pop() || "" : token;
    const border = background + edge;
    const rule = (left: string, right: string) => border + left + "─".repeat(width - 2) + right + reset;
    const rows = [rule("┌", "┐")];
    for (const [i, item] of items.entries()) {
      const bg = this.#firstVisible + i === active ? selected : background;
      const label = fit(item.label, textWidth);
      const room = textWidth - wcswidth(label);
      const hint = fit(item.hint, Math.max(0, room - item.gap));
      const padding = room - wcswidth(hint);
      const beforeHint = item.isAlias ? padding : Math.min(item.gap, padding);
      rows.push(border + "│" + bg + " " + normal + highlight(label, query)
        + " ".repeat(beforeHint) + muted + hint + " ".repeat(padding - beforeHint) + " " + border + "│" + reset);
    }
    rows.push(rule("└", "┘"));
    return rows.map(data => ({ startX: x, length: width, data }));
  }
}
