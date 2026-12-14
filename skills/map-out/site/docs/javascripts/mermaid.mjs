import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@12.3.0/dist/mermaid.esm.min.mjs";
import elk from "https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk@1.0.2/dist/mermaid-layout-elk.esm.min.mjs";
import zenuml from "https://cdn.jsdelivr.net/npm/@mermaid-js/mermaid-zenuml@1.0.1/dist/mermaid-zenuml.esm.min.mjs";

mermaid.registerLayoutLoaders(elk);
await mermaid.registerExternalDiagrams([zenuml]);

// The site renders each diagram in a closed shadow root, so page CSS cannot reach it.
// These rules are appended to each rendered SVG: a halo in the page colour behind
// every label so a line never shows through text, outlined group boxes, and ZenUML's
// fixed light colours mapped to the site palette.
const bg = "var(--md-default-bg-color)";
const panel = "var(--md-mermaid-node-bg-color)";
const accent = "var(--md-mermaid-node-fg-color)";
const line = "var(--md-mermaid-edge-color)";
const text = "var(--md-mermaid-label-fg-color)";
const mapCSS = `
.messageText,.loopText,.loopText>tspan,.noteText>tspan,.edgeLabel text,
.message-label,.return-label,.fragment-condition,.comment-text{
  paint-order:stroke;stroke:${bg}!important;stroke-width:6px;stroke-linejoin:round}
.message-label,.return-label{stroke-width:3px}
.message-label,.return-label{transform:translateY(-4px)}
.comment-text,.fragment-condition{opacity:1!important}
.comment-text{transform:translateY(-7px)}
.seq-number{display:none}
.edgeLabel,.edgeLabel p,.edgeLabel span{color:${text}!important;font-weight:500}
.cluster rect,.cluster[data-look=neo] rect{fill:none!important;stroke:${line}!important;stroke-opacity:.45}
.edgeLabel rect,.labelBkg{stroke:none!important}
.labelBkg{background-color:${bg}!important}
text{font-family:var(--md-text-font-family)!important}
.actor-line,.lifeline{stroke:${line}!important;stroke-opacity:.45}
.frame-border-outer{fill:${line}!important;fill-opacity:.45}
.frame-border-inner,.frame-header-bg,.group-title-bg{fill:${bg}!important}
.frame-header-line,.fragment-border,.group-outline{stroke:${line}!important}
.participant-box,.occurrence{fill:${panel}!important;stroke:${accent}!important}
.fragment-header{fill:${panel}!important;fill-opacity:1!important}
.message-line,.return-line,.return-arrow{stroke:${line}!important}
.arrow-head{fill:${line}!important;stroke:${line}!important}
.arrow-open{fill:none!important}
.frame-title,.participant-label,.message-label,.return-label,.fragment-label,
.fragment-condition,.fragment-section-label,.comment-text,.group-title-text{fill:${text}!important}
.participant-icon{color:${text}!important}
.return-icon{fill:${line}!important}
`;
const render = mermaid.render.bind(mermaid);
mermaid.render = async (id, source) => {
  const result = await render(id, source);
  // The site's rule that hollows class arrowheads is scoped to the diagram id, so this one is too.
  const arrowheads = `#${id} defs marker.marker.dependency.classDiagram path{fill:${line}!important}`;
  return { ...result, svg: result.svg.replace(/<\/svg>\s*$/, `<style>${mapCSS}${arrowheads}</style></svg>`) };
};
window.mermaid = mermaid;
