import { asset } from "./asset";

/** Skill and link icons: a built-in name, or the address of an uploaded image. */
export function Icon({ name, size = 32, className = "" }) {
  const src = name?.startsWith("/") ? name : `/art/icons/${name || "code"}.png`;
  return <img src={asset(src)} alt="" width={size} height={size} loading="lazy" className={`pixelated shrink-0 object-contain ${className}`} style={{ width: size, height: size }} />;
}

const GLYPHS = {
  close: ["#.....#", "##...##", ".##.##.", "..###..", ".##.##.", "##...##", "#.....#"],
  menu: ["#######", "#######", ".......", "#######", "#######", ".......", "#######"],
  out: ["..#####", ".....##", "....#.#", "...#..#", "..#...#", ".#.....", "#......"],
  down: ["...#...", "...#...", "...#...", "#..#..#", ".#.#.#.", "..###..", "...#..."],
  save: ["...#...", "...#...", ".#.#.#.", "..###..", "...#...", ".......", "#######"],
  up: ["...#...", "..###..", ".#.#.#.", "#..#..#", "...#...", "...#...", "...#..."],
  plus: ["...#...", "...#...", "...#...", "#######", "...#...", "...#...", "...#..."],
  check: [".......", "......#", ".....##", "#...##.", "##.##..", ".###...", "..#...."],
  star: ["...#...", "..###..", "#######", ".#####.", "..###..", ".##.##.", ".#...#."],
};

/** Small one-colour interface marks that inherit the text colour. */
export function Glyph({ name, size = 14, className = "" }) {
  const d = GLYPHS[name].flatMap((row, y) => [...row].map((c, x) => (c === "#" ? `M${x} ${y}h1v1h-1z` : ""))).join("");
  return (
    <svg viewBox="0 0 7 7" width={size} height={size} fill="currentColor" shapeRendering="crispEdges" aria-hidden="true" className={`shrink-0 ${className}`}>
      <path d={d} />
    </svg>
  );
}
