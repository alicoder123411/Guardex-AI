import { useRef, useState } from 'react';

export default function ReferenceSelector({ imageUrl, appleRef, orangeRef, onSelectApple, onSelectOrange }) {
  const imgRef = useRef(null);
  const [activeClass, setActiveClass] = useState('apple');
  const [dragStart, setDragStart] = useState(null);
  const [draftBox, setDraftBox] = useState(null);

  if (!imageUrl) {
    return null;
  }

  const getRelativePoint = (event) => {
    const rect = imgRef.current.getBoundingClientRect();
    const x = Math.max(0, Math.min(rect.width, event.clientX - rect.left));
    const y = Math.max(0, Math.min(rect.height, event.clientY - rect.top));
    return { x, y, rect };
  };

  const handleMouseDown = (event) => {
    event.preventDefault();
    const pt = getRelativePoint(event);
    setDragStart(pt);
    setDraftBox({ x: pt.x, y: pt.y, w: 0, h: 0 });
  };

  const handleMouseMove = (event) => {
    if (!dragStart) return;
    const pt = getRelativePoint(event);
    setDraftBox({
      x: Math.min(dragStart.x, pt.x),
      y: Math.min(dragStart.y, pt.y),
      w: Math.abs(pt.x - dragStart.x),
      h: Math.abs(pt.y - dragStart.y),
    });
  };

  const handleMouseUp = () => {
    if (!dragStart || !draftBox || draftBox.w < 8 || draftBox.h < 8) {
      setDragStart(null);
      setDraftBox(null);
      return;
    }

    const imgEl = imgRef.current;
    const scaleX = imgEl.naturalWidth / imgEl.clientWidth;
    const scaleY = imgEl.naturalHeight / imgEl.clientHeight;

    const naturalBox = {
      x: Math.round(draftBox.x * scaleX),
      y: Math.round(draftBox.y * scaleY),
      w: Math.round(draftBox.w * scaleX),
      h: Math.round(draftBox.h * scaleY),
    };

    if (activeClass === 'apple') {
      onSelectApple(naturalBox);
    } else {
      onSelectOrange(naturalBox);
    }

    setDragStart(null);
    setDraftBox(null);
  };

  const toDisplayStyle = (box) => {
    if (!box || !imgRef.current || !imgRef.current.clientWidth) return null;
    const sx = imgRef.current.clientWidth / imgRef.current.naturalWidth;
    const sy = imgRef.current.clientHeight / imgRef.current.naturalHeight;
    return {
      left: `${box.x * sx}px`,
      top: `${box.y * sy}px`,
      width: `${box.w * sx}px`,
      height: `${box.h * sy}px`,
    };
  };

  const appleStyle = toDisplayStyle(appleRef);
  const orangeStyle = toDisplayStyle(orangeRef);

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-200">Select Reference Objects</h3>
          <p className="text-xs text-slate-400">
            Choose a label below, then click and drag a box around one apple and one orange in the image.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setActiveClass('apple')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium border cursor-pointer ${
              activeClass === 'apple'
                ? 'bg-rose-500/20 text-rose-300 border-rose-500'
                : 'bg-slate-800 text-slate-300 border-slate-700'
            }`}
          >
            Apple Reference {appleRef ? '✓' : ''}
          </button>
          <button
            type="button"
            onClick={() => setActiveClass('orange')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium border cursor-pointer ${
              activeClass === 'orange'
                ? 'bg-amber-500/20 text-amber-300 border-amber-500'
                : 'bg-slate-800 text-slate-300 border-slate-700'
            }`}
          >
            Orange Reference {orangeRef ? '✓' : ''}
          </button>
        </div>
      </div>

      <div
        className="relative inline-block select-none cursor-crosshair border border-slate-800 rounded-lg overflow-hidden"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
      >
        <img
          ref={imgRef}
          src={imageUrl}
          alt="Uploaded reference selection"
          draggable={false}
          className="max-w-full max-h-[480px] block"
        />

        {appleStyle && (
          <div className="absolute border-2 border-rose-500 bg-rose-500/15 pointer-events-none" style={appleStyle}>
            <span className="bg-rose-600 text-white text-[10px] px-1 py-0.5 font-semibold">Apple Ref</span>
          </div>
        )}

        {orangeStyle && (
          <div className="absolute border-2 border-amber-400 bg-amber-400/15 pointer-events-none" style={orangeStyle}>
            <span className="bg-amber-500 text-slate-950 text-[10px] px-1 py-0.5 font-semibold">Orange Ref</span>
          </div>
        )}

        {draftBox && (
          <div
            className="absolute border-2 border-dashed border-sky-400 bg-sky-400/15 pointer-events-none"
            style={{ left: draftBox.x, top: draftBox.y, width: draftBox.w, height: draftBox.h }}
          />
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs text-slate-400">
        <div>
          Apple Ref: {appleRef ? `x=${appleRef.x}, y=${appleRef.y}, w=${appleRef.w}, h=${appleRef.h}` : 'Not selected'}
        </div>
        <div>
          Orange Ref: {orangeRef ? `x=${orangeRef.x}, y=${orangeRef.y}, w=${orangeRef.w}, h=${orangeRef.h}` : 'Not selected'}
        </div>
      </div>
    </div>
  );
}
