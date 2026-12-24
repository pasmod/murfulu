/**
 * The toolbar: what can be done to the text where the caret is.
 *
 * Buttons keep the caret: a press on one must not take the focus out of the
 * text, or a phone would fold its keyboard away at every «پررنگ». One stop of
 * the Tab key reaches the bar and the arrows move inside it, as in any
 * toolbar; Esc in the text comes here.
 *
 * On a phone the bar is one row that scrolls inside itself.
 */

import type { Editor } from "@tiptap/core";
import { type KeyboardEvent, type ReactNode, useEffect, useRef } from "react";

import { useEditorState } from "./editor";
import { ICONS } from "./icons";
import { Menu } from "./Menu";
import { directionOf } from "./schema/latin";
import { isBox } from "./schema/table";
import styles from "./Tools.module.css";

/** What the writer may set, by its Persian name. The values are stored. */
const INKS = [
  { name: "سرخ", value: "#b3261e" },
  { name: "سبز", value: "#1c6b45" },
  { name: "آبی", value: "#1c5c8f" },
  { name: "قهوه‌ای", value: "#8a5a12" },
  { name: "بنفش", value: "#6b3fa0" },
];
const MARKERS = [
  { name: "زرد", value: "#fff2a8" },
  { name: "سبز", value: "#d5f0dc" },
  { name: "آبی", value: "#d6e8f7" },
  { name: "صورتی", value: "#fbd9e0" },
];

const STYLES = [
  { level: 0, name: "متن" },
  { level: 1, name: "عنوان سند" },
  { level: 2, name: "عنوان بخش" },
  { level: 3, name: "عنوان زیربخش" },
  { level: 4, name: "عنوان کوچک" },
] as const;

type Level = 1 | 2 | 3 | 4;

interface ToolProps {
  name: string;
  pressed?: boolean;
  disabled?: boolean;
  onPress: () => void;
  children: ReactNode;
}

function Tool({ name, pressed, disabled, onPress, children }: ToolProps) {
  return (
    <button
      type="button"
      className={styles.tool}
      title={name}
      aria-label={name}
      aria-pressed={pressed}
      // Not `disabled`: that would drop the focus of whoever undoes the last
      // step with the keyboard, and with it the way into the bar.
      aria-disabled={disabled}
      onMouseDown={(event) => event.preventDefault()}
      onClick={disabled ? undefined : onPress}
    >
      {children}
    </button>
  );
}

/** The line the caret is in, and whether it runs right to left. */
function leftToRight(editor: Editor): boolean {
  const line = editor.state.selection.$head.parent;
  return ((line.attrs.dir as string | null) ?? directionOf(line.textContent)) === "ltr";
}

function turn(editor: Editor): void {
  const wanted = leftToRight(editor) ? "rtl" : "ltr";
  editor
    .chain()
    .focus()
    .command(({ state, tr }) => {
      const { from, to } = state.selection;
      state.doc.nodesBetween(from, to, (node, at) => {
        if (!node.isTextblock) return;
        // What the letters say anyway is not written down.
        const own = directionOf(node.textContent) === wanted ? null : wanted;
        tr.setNodeAttribute(at, "dir", own);
      });
      return true;
    })
    .run();
}

function Colours({
  name,
  icon,
  none,
  choices,
  onChoose,
}: {
  name: string;
  icon: ReactNode;
  none: string;
  choices: { name: string; value: string }[];
  onChoose: (value: string | null) => void;
}) {
  return (
    <Menu name={name} icon={icon}>
      {(close) => (
        <>
          {choices.map((one) => (
            <button
              key={one.value}
              type="button"
              onClick={() => {
                onChoose(one.value);
                close();
              }}
            >
              <span
                className={styles.swatch}
                ref={(swatch) => {
                  if (swatch) swatch.style.backgroundColor = one.value;
                }}
              />
              {one.name}
            </button>
          ))}
          <button
            type="button"
            onClick={() => {
              onChoose(null);
              close();
            }}
          >
            <span className={styles.swatch} data-none="true" />
            {none}
          </button>
        </>
      )}
    </Menu>
  );
}

/** The table the caret is in: `box` for an answer box, which has one cell. */
function tableAt(editor: Editor): "none" | "grid" | "box" {
  const { $head } = editor.state.selection;
  for (let depth = $head.depth; depth > 0; depth -= 1) {
    const node = $head.node(depth);
    if (node.type.name === "table") return isBox(node) ? "box" : "grid";
  }
  return "none";
}

function TableTools({ editor }: { editor: Editor }) {
  const where = tableAt(editor);
  const actions: [string, () => boolean][] = [
    ["ردیف تازه در بالا", () => editor.chain().focus().addRowBefore().run()],
    ["ردیف تازه در پایین", () => editor.chain().focus().addRowAfter().run()],
    ["ستون تازه در راست", () => editor.chain().focus().addColumnBefore().run()],
    ["ستون تازه در چپ", () => editor.chain().focus().addColumnAfter().run()],
    ["حذف ردیف", () => editor.chain().focus().deleteRow().run()],
    ["حذف ستون", () => editor.chain().focus().deleteColumn().run()],
    ["حذف جدول", () => editor.chain().focus().deleteTable().run()],
  ];
  return (
    <Menu name="جدول" icon={ICONS.table}>
      {(close) => (
        <>
          <button
            type="button"
            disabled={where !== "none"}
            onClick={() => {
              editor.chain().focus().insertTable({ rows: 3, cols: 3 }).run();
              close();
            }}
          >
            جدول تازه (۳ در ۳)
          </button>
          {actions.map(([name, act]) => (
            <button
              key={name}
              type="button"
              disabled={where !== "grid"}
              onClick={() => {
                act();
                close();
              }}
            >
              {name}
            </button>
          ))}
        </>
      )}
    </Menu>
  );
}

/** One stop for Tab, the arrows inside. */
function useOneStop() {
  const bar = useRef<HTMLDivElement>(null);
  const stops = () => [
    ...(bar.current?.querySelectorAll<HTMLElement>("button, select") ?? []),
  ].filter((one) => !one.closest("[data-panel]"));

  useEffect(() => {
    stops().forEach((one, at) => {
      one.tabIndex = at === 0 ? 0 : -1;
    });
  }, []);

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    const step = { ArrowLeft: 1, ArrowRight: -1 }[event.key];
    if (!step || (event.target as HTMLElement).closest("[data-panel]")) return;
    event.preventDefault();
    const all = stops();
    const at = all.indexOf(document.activeElement as HTMLElement);
    const next = all[(at + step + all.length) % all.length];
    if (!next) return;
    for (const one of all) one.tabIndex = one === next ? 0 : -1;
    next.focus();
  };
  return { bar, onKeyDown };
}

export function Tools({ editor }: { editor: Editor }) {
  useEditorState(editor);
  const { bar, onKeyDown } = useOneStop();
  const act = () => editor.chain().focus();
  const level = editor.isActive("heading")
    ? (editor.getAttributes("heading").level as Level)
    : 0;

  return (
    <div
      ref={bar}
      id="document-tools"
      className={styles.bar}
      role="toolbar"
      aria-label="ابزار نوشتن"
      tabIndex={-1}
      onKeyDown={onKeyDown}
    >
      <div className={styles.group}>
        <Tool name="واگرد" disabled={!editor.can().undo()} onPress={() => act().undo().run()}>
          {ICONS.undo}
        </Tool>
        <Tool name="ازنو" disabled={!editor.can().redo()} onPress={() => act().redo().run()}>
          {ICONS.redo}
        </Tool>
      </div>

      <div className={styles.group}>
        <select
          className={styles.style}
          aria-label="سبک بند"
          value={level}
          onChange={(event) => {
            const wanted = Number(event.target.value) as Level | 0;
            if (wanted) act().setHeading({ level: wanted }).run();
            else act().setParagraph().run();
          }}
        >
          {STYLES.map((one) => (
            <option key={one.level} value={one.level}>
              {one.name}
            </option>
          ))}
        </select>
      </div>

      <div className={styles.group}>
        <Tool name="پررنگ" pressed={editor.isActive("bold")} onPress={() => act().toggleBold().run()}>
          <b lang="en">B</b>
        </Tool>
        <Tool name="خوابیده" pressed={editor.isActive("italic")} onPress={() => act().toggleItalic().run()}>
          <i lang="en">I</i>
        </Tool>
        <Tool name="زیرخط" pressed={editor.isActive("underline")} onPress={() => act().toggleUnderline().run()}>
          <u lang="en">U</u>
        </Tool>
        <Tool name="خط‌خورده" pressed={editor.isActive("strike")} onPress={() => act().toggleStrike().run()}>
          <s lang="en">S</s>
        </Tool>
        <Colours
          name="رنگ نوشته"
          icon={ICONS.ink}
          none="رنگ معمولی"
          choices={INKS}
          onChoose={(value) =>
            value ? act().setColor(value).run() : act().unsetColor().run()
          }
        />
        <Colours
          name="رنگ پشت نوشته"
          icon={ICONS.marker}
          none="بی‌رنگ"
          choices={MARKERS}
          onChoose={(value) =>
            value ? act().setHighlight({ color: value }).run() : act().unsetHighlight().run()
          }
        />
      </div>

      <div className={styles.group}>
        <Tool name="فهرست نقطه‌ای" pressed={editor.isActive("bulletList")} onPress={() => act().toggleBulletList().run()}>
          {ICONS.bullets}
        </Tool>
        <Tool name="فهرست شماره‌دار" pressed={editor.isActive("orderedList")} onPress={() => act().toggleOrderedList().run()}>
          {ICONS.numbers}
        </Tool>
        <Tool name="بند از چپ به راست" pressed={leftToRight(editor)} onPress={() => turn(editor)}>
          {ICONS.leftToRight}
        </Tool>
        <TableTools editor={editor} />
      </div>
    </div>
  );
}
