import {
  useEffect,
  useMemo,
  useRef,
  useState,
  type PointerEvent as ReactPointerEvent,
} from "react";
import {
  layoutAtlas,
  pairKey,
  witnessPairs,
  type Point,
  type Projection,
  type Witness,
} from "../../domain/atlas";
const W = 1200,
  H = 720;
type Camera = { x: number; y: number; k: number };
const clamp = (n: number, min: number, max: number) =>
  Math.max(min, Math.min(max, n));
const palette: Record<string, string> = {
  domain: "#9aa9a0",
  hypothesis: "#8793a8",
  shared_input: "#879663",
  recorded_comparison: "#637e96",
  balance_sheet: "#af9480",
  derivation: "#167b72",
  component: "#167b72",
  benchmark: "#326bb0",
  contrast: "#326bb0",
  context: "#ad762f",
  hypothesis_local: "#aa4b92",
};
export const witnessColor = (w: Witness) =>
  palette[w.type === "relation" ? w.relation.kind : w.layer] ?? "#84918b";
const dash = (w: Witness) =>
  w.type === "local"
    ? "5 4"
    : w.type === "relation"
      ? w.relation.kind === "context"
        ? "3 5"
        : undefined
      : w.layer === "recorded_comparison"
        ? undefined
        : "4 4";
const canArrow = (w: Witness) =>
  w.type === "local"
    ? w.hypothesis.directed
    : w.type === "relation" &&
      (w.relation.kind === "derivation" || w.relation.kind === "component");
type CanvasProps = {
  layout: ReturnType<typeof layoutAtlas>;
  layoutKey: string;
  fitKey: string;
  ids: string[];
  names: Record<string, string>;
  available: Set<string>;
  witnesses: Witness[];
  graph: Projection;
  grouped: boolean;
  focus: string;
  selected: string[];
  path: string[];
  domainLayout: boolean;
  inspectNode: (id: string) => void;
  selectNode: (id: string) => void;
  inspectWitness: (key: string) => void;
  inspectPair: (a: string, b: string) => void;
  onReset: () => void;
};
function center(points: Point[]) {
  return {
    x: points.reduce((sum, p) => sum + p.x, 0) / points.length,
    y: points.reduce((sum, p) => sum + p.y, 0) / points.length,
  };
}
function curve(a: Point, b: Point, offset = 0) {
  if (!offset) return "M " + a.x + " " + a.y + " L " + b.x + " " + b.y;
  const len = Math.hypot(b.x - a.x, b.y - a.y) || 1;
  return `M ${a.x} ${a.y} Q ${(a.x + b.x) / 2 - ((b.y - a.y) / len) * offset} ${(a.y + b.y) / 2 + ((b.x - a.x) / len) * offset} ${b.x} ${b.y}`;
}
function fit(points: Point[]): Camera {
  if (!points.length) return { x: 0, y: 0, k: 1 };
  const minX = Math.min(...points.map((p) => p.x)) - 75,
    maxX = Math.max(...points.map((p) => p.x)) + 75;
  const minY = Math.min(...points.map((p) => p.y)) - 65,
    maxY = Math.max(...points.map((p) => p.y)) + 65;
  const k = clamp(Math.min(W / (maxX - minX), H / (maxY - minY)), 0.15, 3.1);
  return {
    x: W / 2 - (k * (minX + maxX)) / 2,
    y: H / 2 - (k * (minY + maxY)) / 2,
    k,
  };
}
export function AtlasCanvas(props: CanvasProps) {
  const {
    layout,
    layoutKey,
    fitKey,
    ids,
    names,
    available,
    witnesses,
    graph,
    grouped,
    focus,
    selected,
    path,
    domainLayout,
    inspectNode,
    selectNode,
    inspectPair,
    inspectWitness,
  } = props;
  const svg = useRef<SVGSVGElement>(null);
  const [moves, setMoves] = useState<Record<string, Point>>({});
  const [camera, setCamera] = useState<Camera>(() =>
    fit(
      ids.flatMap((id) =>
        layout.positions[id] ? [layout.positions[id]!] : [],
      ),
    ),
  );
  const cameraRef = useRef(camera);
  cameraRef.current = camera;
  const pos = { ...layout.positions, ...moves };
  const posRef = useRef(pos);
  posRef.current = pos;
  const idsSet = useMemo(() => new Set(ids), [ids]);
  const selectedSet = new Set(selected),
    pathSet = new Set(path.slice(1).map((id, i) => pairKey(path[i]!, id)));
  const [hover, setHover] = useState("");
  const pointers = useRef(new Map<number, Point>());
  const gesture = useRef<{
    node?: string;
    start: Point;
    moved: boolean;
    shift: boolean;
    pinched: boolean;
  } | null>(null);
  const updateCamera = (next: Camera) => {
    cameraRef.current = next;
    setCamera(next);
  };
  const point = (clientX: number, clientY: number) => {
    const m = svg.current?.getScreenCTM();
    if (!m) return { x: clientX, y: clientY };
    const p = new DOMPoint(clientX, clientY).matrixTransform(m.inverse());
    return { x: p.x, y: p.y };
  };
  function zoom(at: Point, factor: number) {
    const c = cameraRef.current,
      k = clamp(c.k * factor, 0.15, 8);
    updateCamera({
      k,
      x: at.x - ((at.x - c.x) * k) / c.k,
      y: at.y - ((at.y - c.y) * k) / c.k,
    });
  }
  const viewFit = () =>
    updateCamera(
      fit(
        ids.flatMap((id) => (posRef.current[id] ? [posRef.current[id]!] : [])),
      ),
    );
  useEffect(() => {
    setMoves({});
    updateCamera(
      fit(
        ids.flatMap((id) =>
          layout.positions[id] ? [layout.positions[id]!] : [],
        ),
      ),
    );
  }, [layoutKey]);
  useEffect(() => {
    viewFit();
  }, [fitKey]);
  useEffect(() => {
    const el = svg.current;
    if (!el) return;
    const handle = (ev: WheelEvent) => {
      ev.preventDefault();
      zoom(point(ev.clientX, ev.clientY), Math.exp(-ev.deltaY * 0.0016));
    };
    el.addEventListener("wheel", handle, { passive: false });
    return () => el.removeEventListener("wheel", handle);
  }, []);
  function start(e: ReactPointerEvent<SVGElement>, node?: string) {
    if (e.button !== 0 && e.pointerType === "mouse") return;
    e.stopPropagation();
    const p = point(e.clientX, e.clientY);
    pointers.current.set(e.pointerId, p);
    if (pointers.current.size === 1)
      gesture.current = {
        node,
        start: p,
        moved: false,
        shift: e.shiftKey,
        pinched: false,
      };
    else if (gesture.current) {
      gesture.current.pinched = true;
      gesture.current.moved = true;
      gesture.current.node = undefined;
    }
    svg.current?.setPointerCapture(e.pointerId);
  }
  function move(e: ReactPointerEvent<SVGSVGElement>) {
    const prev = pointers.current.get(e.pointerId),
      g = gesture.current;
    if (!prev || !g) return;
    const next = point(e.clientX, e.clientY);
    const old = [...pointers.current.values()];
    pointers.current.set(e.pointerId, next);
    const dx = next.x - prev.x,
      dy = next.y - prev.y;
    if (Math.hypot(next.x - g.start.x, next.y - g.start.y) > 4) g.moved = true;
    if (pointers.current.size >= 2) {
      const curr = [...pointers.current.values()],
        a = old[0]!,
        b = old[1]!,
        c = curr[0]!,
        d = curr[1]!;
      const factor =
        Math.hypot(c.x - d.x, c.y - d.y) /
        Math.max(1, Math.hypot(a.x - b.x, a.y - b.y));
      const before = center([a, b]),
        after = center([c, d]),
        cam = cameraRef.current,
        k = clamp(cam.k * factor, 0.15, 8);
      updateCamera({
        k,
        x: after.x - ((before.x - cam.x) * k) / cam.k,
        y: after.y - ((before.y - cam.y) * k) / cam.k,
      });
      return;
    }
    if (g.node && g.moved && !g.pinched) {
      const node = g.node,
        p = posRef.current[node]!,
        k = cameraRef.current.k;
      const moved = { x: p.x + dx / k, y: p.y + dy / k };
      posRef.current = { ...posRef.current, [node]: moved };
      setMoves((v) => ({ ...v, [node]: moved }));
    } else if (g.moved) {
      const c = cameraRef.current;
      updateCamera({ ...c, x: c.x + dx, y: c.y + dy });
    }
  }
  function end(e: ReactPointerEvent<SVGSVGElement>, cancel = false) {
    const g = gesture.current;
    pointers.current.delete(e.pointerId);
    if (svg.current?.hasPointerCapture(e.pointerId))
      svg.current.releasePointerCapture(e.pointerId);
    if (!pointers.current.size) {
      if (!cancel && g?.node && !g.moved && !g.pinched) {
        if (g.shift) selectNode(g.node);
        inspectNode(g.node);
      }
      gesture.current = null;
    }
  }
  const line = (
    key: string,
    a: Point,
    b: Point,
    w: Witness,
    onInspect: () => void,
    offset = 0,
    highlight = false,
    arrow = false,
  ) => {
    const endPoint = arrow
      ? {
          x:
            b.x -
            ((b.x - a.x) * 9) / Math.max(10, Math.hypot(b.x - a.x, b.y - a.y)),
          y:
            b.y -
            ((b.y - a.y) * 9) / Math.max(10, Math.hypot(b.x - a.x, b.y - a.y)),
        }
      : b;
    const d = curve(a, endPoint, offset),
      color = witnessColor(w);
    return (
      <g
        key={key}
        className="atlas-edge"
        onPointerDown={(e) => e.stopPropagation()}
        onClick={(e) => {
          e.stopPropagation();
          onInspect();
        }}
      >
        <path
          d={d}
          stroke={highlight ? "#114f48" : color}
          strokeWidth={highlight ? 3 : 1.35}
          strokeDasharray={dash(w)}
          strokeOpacity={highlight ? 1 : grouped ? 0.72 : 0.42}
          fill="none"
          vectorEffect="non-scaling-stroke"
          markerEnd={arrow ? "url(#atlas-arrow)" : undefined}
        />
        <path
          d={d}
          stroke="transparent"
          strokeWidth="9"
          fill="none"
          vectorEffect="non-scaling-stroke"
        />
        <title>{w.label}</title>
      </g>
    );
  };
  const visiblePositions = ids.flatMap((id) => (pos[id] ? [pos[id]!] : []));
  return (
    <div className="atlas-canvas-shell">
      <div className="atlas-canvas-toolbar">
        <div className="atlas-zoom">
          <button
            onClick={() => zoom({ x: W / 2, y: H / 2 }, 1.3)}
            aria-label="Zoom in"
          >
            +
          </button>
          <button
            onClick={() => zoom({ x: W / 2, y: H / 2 }, 1 / 1.3)}
            aria-label="Zoom out"
          >
            −
          </button>
          <button onClick={viewFit}>Fit view</button>
          <button
            disabled={!idsSet.has(focus) || !pos[focus]}
            onClick={() => {
              const p = posRef.current[focus];
              if (!p) return;
              const k = Math.max(cameraRef.current.k, 1.6);
              updateCamera({ k, x: W / 2 - p.x * k, y: H / 2 - p.y * k });
            }}
          >
            Center focus
          </button>
          <button
            onClick={() => {
              setMoves({});
              updateCamera(
                fit(
                  ids.flatMap((id) =>
                    layout.positions[id] ? [layout.positions[id]!] : [],
                  ),
                ),
              );
              props.onReset();
            }}
          >
            Reset positions
          </button>
        </div>
        <span>
          {Math.round(camera.k * 100)}% · {ids.length} indicators
        </span>
      </div>
      <svg
        ref={svg}
        className="atlas-canvas"
        viewBox={`0 0 ${W} ${H}`}
        aria-label="Interactive economic atlas canvas"
        role="group"
        tabIndex={0}
        onPointerDown={(e) => start(e)}
        onPointerMove={move}
        onPointerUp={(e) => end(e)}
        onPointerCancel={(e) => end(e, true)}
        onLostPointerCapture={(e) => {
          if (pointers.current.has(e.pointerId)) end(e, true);
        }}
        onKeyDown={(e) => {
          if (e.target !== svg.current) return;
          if (e.key === "+" || e.key === "=") {
            e.preventDefault();
            zoom({ x: W / 2, y: H / 2 }, 1.3);
          } else if (e.key === "-") {
            e.preventDefault();
            zoom({ x: W / 2, y: H / 2 }, 1 / 1.3);
          } else if (e.key === "0") {
            e.preventDefault();
            viewFit();
          } else if (e.key.startsWith("Arrow")) {
            e.preventDefault();
            const c = cameraRef.current;
            updateCamera({
              ...c,
              x:
                c.x +
                (e.key === "ArrowLeft" ? 50 : e.key === "ArrowRight" ? -50 : 0),
              y:
                c.y +
                (e.key === "ArrowUp" ? 50 : e.key === "ArrowDown" ? -50 : 0),
            });
          }
        }}
      >
        <defs>
          <pattern
            id="atlas-dots"
            width="20"
            height="20"
            patternUnits="userSpaceOnUse"
          >
            <circle cx="2" cy="2" r=".7" fill="#c4d0d0" />
          </pattern>
          <marker
            id="atlas-arrow"
            markerWidth="6"
            markerHeight="6"
            refX="5"
            refY="3"
            orient="auto"
          >
            <path d="M0 0L6 3L0 6Z" fill="#496864" />
          </marker>
        </defs>
        <rect width={W} height={H} fill="#f7faf9" />
        <rect width={W} height={H} fill="url(#atlas-dots)" opacity=".5" />
        <g transform={`translate(${camera.x} ${camera.y}) scale(${camera.k})`}>
          {layout.bounds.map((b) => {
            const domain = witnesses.find(
              (w) =>
                w.type === "group" &&
                w.layer === "domain" &&
                w.label === b.label,
            );
            const count = ids.filter(
              (id) =>
                layout.positions[id] &&
                layout.positions[id]!.x >= b.x &&
                layout.positions[id]!.x <= b.x + b.w &&
                layout.positions[id]!.y >= b.y &&
                layout.positions[id]!.y <= b.y + b.h,
            ).length;
            if (!count) return null;
            return (
              <g key={b.key} className="atlas-zone">
                <rect
                  x={b.x}
                  y={b.y}
                  width={b.w}
                  height={b.h}
                  rx="10"
                  fill={domainLayout ? "#eaf1ed" : "#edf1f6"}
                  fillOpacity=".72"
                  stroke={grouped && domain ? "#9cae9e" : "#d0dad7"}
                  strokeDasharray={grouped && domain ? undefined : "5 6"}
                />
                <text
                  x={b.x + 12}
                  y={b.y + 20}
                  fontSize="12"
                  fontWeight="650"
                  fill="#405c53"
                  onPointerDown={(e) => {
                    if (grouped && domain) e.stopPropagation();
                  }}
                  onClick={() => {
                    if (grouped && domain) inspectWitness(domain.key);
                  }}
                  style={{ cursor: grouped && domain ? "pointer" : "default" }}
                >
                  {b.label} · {count}
                </text>
              </g>
            );
          })}
          {grouped
            ? witnesses.map((w, i) => {
                const members = w.members.filter(
                  (id) => idsSet.has(id) && pos[id],
                );
                if (
                  members.length < 2 ||
                  (w.type === "group" && w.layer === "domain" && domainLayout)
                )
                  return null;
                if (
                  w.type === "relation" &&
                  w.relation.kind === "derivation" &&
                  !members.includes(
                    w.relation.participants.find((p) => p.role === "output")!
                      .metric_id,
                  )
                )
                  return null;
                if (
                  members.length === 2 &&
                  !(w.type === "relation" && w.relation.kind === "derivation")
                ) {
                  const [a, b] = members as [string, string];
                  const arrow = canArrow(w);
                  let from = a,
                    to = b;
                  if (
                    w.type === "relation" &&
                    w.relation.kind === "component"
                  ) {
                    from = w.relation.participants.find(
                      (p) => p.role === "component",
                    )!.metric_id;
                    to = from === a ? b : a;
                  }
                  return line(
                    w.key,
                    pos[from]!,
                    pos[to]!,
                    w,
                    () => inspectPair(a, b),
                    0,
                    pathSet.has(pairKey(a, b)),
                    arrow,
                  );
                }
                const c = center(members.map((id) => pos[id]!));
                c.x += ((i % 5) - 2) * 9;
                c.y += ((i % 7) - 3) * 8;
                const color = witnessColor(w);
                return (
                  <g key={w.key}>
                    {members.map((id) => {
                      const role =
                        w.type === "relation"
                          ? w.relation.participants.find(
                              (p) => p.metric_id === id,
                            )?.role
                          : undefined;
                      return role === "output"
                        ? line(
                            w.key + id,
                            c,
                            pos[id]!,
                            w,
                            () => inspectWitness(w.key),
                            0,
                            false,
                            true,
                          )
                        : line(
                            w.key + id,
                            pos[id]!,
                            c,
                            w,
                            () => inspectWitness(w.key),
                            0,
                            false,
                            !!role,
                          );
                    })}
                    <g
                      className="atlas-edge"
                      onPointerDown={(e) => e.stopPropagation()}
                      onClick={() => inspectWitness(w.key)}
                    >
                      <rect
                        x={c.x - 5}
                        y={c.y - 5}
                        width="10"
                        height="10"
                        transform={`rotate(45 ${c.x} ${c.y})`}
                        fill={color}
                        stroke="#fff"
                        strokeWidth="1.3"
                      />
                      <title>
                        {w.label} · {members.length} participants
                      </title>
                    </g>
                  </g>
                );
              })
            : [...graph.pairs.values()].flatMap((p) =>
                p.witnesses.map((w, i) => {
                  const oriented = witnessPairs(w).find(
                    ([a, b]) => pairKey(a, b) === p.key,
                  ) ?? [p.a, p.b];
                  return line(
                    p.key + w.key,
                    pos[oriented[0]]!,
                    pos[oriented[1]]!,
                    w,
                    () => inspectPair(p.a, p.b),
                    (i - (p.witnesses.length - 1) / 2) * 12,
                    pathSet.has(p.key),
                    canArrow(w),
                  );
                }),
              )}
          {path.slice(1).map((b, i) => {
            const a = path[i]!;
            if (!pos[a] || !pos[b] || !idsSet.has(a) || !idsSet.has(b))
              return null;
            return (
              <path
                key={pairKey(a, b)}
                d={curve(pos[a]!, pos[b]!)}
                fill="none"
                stroke="#145c50"
                strokeWidth="3"
                strokeDasharray="7 4"
                vectorEffect="non-scaling-stroke"
                pointerEvents="none"
              />
            );
          })}
          {ids.map((id) => {
            const p = pos[id];
            if (!p) return null;
            const picked = selectedSet.has(id),
              active = focus === id,
              label = names[id] ?? id;
            return (
              <g
                key={id}
                className="atlas-node"
                data-node-id={id}
                transform={`translate(${p.x} ${p.y})`}
                onPointerDown={(e) => start(e, id)}
                onPointerEnter={() => setHover(id)}
                onPointerLeave={() => setHover("")}
                role="button"
                tabIndex={active ? 0 : -1}
                aria-label={
                  label +
                  ", " +
                  (available.has(id) ? "data available" : "metadata only")
                }
                aria-pressed={picked}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    e.stopPropagation();
                    if (e.shiftKey) selectNode(id);
                    inspectNode(id);
                  }
                }}
              >
                {(active || picked || path.includes(id)) && (
                  <circle
                    r={active ? 14 : 12}
                    fill="none"
                    stroke={picked ? "#207e70" : "#396a9d"}
                    strokeWidth={active ? 2.7 : 2}
                    vectorEffect="non-scaling-stroke"
                  />
                )}
                <circle
                  r="8"
                  fill={available.has(id) ? "#287e70" : "#c1ccca"}
                  stroke={available.has(id) ? "#17534d" : "#738781"}
                  strokeWidth="1.2"
                  vectorEffect="non-scaling-stroke"
                />
                {picked && <circle r="2.6" fill="#fff" />}
                {(active || picked || hover === id || camera.k > 1.8) && (
                  <text
                    x="12"
                    y="4"
                    fontWeight={active ? 700 : 500}
                    fontSize="11"
                    fill="#1b3934"
                    stroke="#f7faf9"
                    strokeWidth="2.8"
                    paintOrder="stroke"
                    pointerEvents="none"
                  >
                    {label.length > 34 ? label.slice(0, 32) + "…" : label}
                  </text>
                )}
                <title>{label}</title>
              </g>
            );
          })}
        </g>
        {!visiblePositions.length && (
          <text
            x={W / 2}
            y={H / 2}
            textAnchor="middle"
            fill="#47635a"
            fontSize="23"
          >
            No indicators match the canvas filters
          </text>
        )}
      </svg>
      <div className="atlas-canvas-foot">
        <span>
          Drag background to pan · Wheel or pinch to zoom · Drag indicators to
          reposition
        </span>
        <span>Click to inspect · Shift-click to select</span>
      </div>
    </div>
  );
}
