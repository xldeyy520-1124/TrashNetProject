import argparse
import re
from pathlib import Path

import gradio as gr

from guide import ALIASES, COMPOSITE, EN_GUIDE, GUIDE, HOME_EN, HOME_ZH, SPECIAL
from predict import Classifier
from project import DATA_DIR, ROOT, default_model, image_files


CSS = """
body .gradio-container {width: 100%; max-width: none !important; margin: 0 !important;
                        padding-inline: clamp(12px, 2.4vw, 42px) !important;}
#language-choice label:last-of-type span {font-family: 'Times New Roman', Times, serif !important;}
.locale-zh {--page-serif: SimSun, '宋体', 'Songti SC', serif;}
.locale-en {--page-serif: 'Times New Roman', Times, serif;}
.locale-zh, .locale-en,
:is(.locale-zh, .locale-en) :is(h1, h2, h3, p, strong, a, button, label, input, textarea, span) {
    font-family: var(--page-serif) !important;
}
.locale-zh ul, .locale-en ul {list-style-type: disc !important;}
.sorting-reference img {object-fit: contain !important; width: 100%;}
.local-notice {text-align: center; margin-block: 1rem;}
.guide-card p {font-size: 1.05rem; line-height: 1.65; max-width: none;}
.intro p {max-width: none; font-size: 1.15rem; line-height: 1.65;}
.intro h1 {font-size: clamp(2rem, 5vw, 3.8rem); color: #194937; margin: 0;}
.intro {padding: 1.5rem .25rem;}
.guide-card {border-radius: 18px; padding: 14px; min-width: 240px !important;}
.guide-photo img {object-fit: cover !important;}
.result h2 {color: #194937;}
"""


def contains_hint(text, term):
    if term.isascii():
        return bool(re.search(rf"\b{re.escape(term)}\b", text))
    return term in text


def matching_terms(text, terms):
    return any(contains_hint(text, term) for term in terms)


def advice(description, scores, english=False):
    text = description.strip().lower()
    top = max(scores, key=scores.get)
    hints = [label for label, terms in ALIASES.items() if matching_terms(text, terms)]
    if english:
        return english_advice(text, scores, top, hints)
    if matching_terms(text, SPECIAL):
        return ("## 请先查专门的投放指引\n"
                "描述里提到的物品可能需要单独处理。图像模型只认识 TrashNet 的六类，"
                "下方分数仅供查看。请按当地对这类物品的指引处理。")
    if matching_terms(text, COMPOSITE):
        return ("## 可能是复合包装\n"
                "物品可能由两种以上材料组成。请查看包装标识，"
                "再按当地指引确认可否拆分及如何投放。下方是图像模型的六类结果。")
    if len(hints) > 1 or (hints and hints[0] != top):
        materials = "、".join(GUIDE[label][0] for label in hints)
        return (f"## 建议复核材质\n"
                f"文字线索指向 **{materials}**，照片最像 **{GUIDE[top][0]}**。\n\n"
                "请先查看物品或包装上的材质标识，再用六类图鉴对照确认。")
    name, material, uses, recovery, handling = GUIDE[top]
    basis = "文字提示与照片首选一致。" if hints else "文字里未匹配到明确材质，以下以照片预测为依据。"
    certainty = "可能属于" if scores[top] >= 0.55 else "较接近（照片线索不足）"
    return (f"## {certainty} · {name}\n{basis}\n\n"
            f"**常见材质**　{material}。具体材质请查看实物标识。\n\n"
            f"**常见用途**　{uses}\n\n**回收去向**　{recovery}\n\n**投放提示**　{handling}")


def english_advice(text, scores, top, hints):
    if matching_terms(text, SPECIAL):
        return ("## Check separate disposal guidance\n"
                "Your description mentions an item that may require separate collection. "
                "The image scores below cover the six TrashNet categories. Check local guidance for this item.")
    if matching_terms(text, COMPOSITE):
        return ("## Possible composite packaging\n"
                "The item may contain several materials. Check the packaging label and local guidance "
                "to see whether it can be separated and how to dispose of it.")
    name, material, uses, recovery, handling = EN_GUIDE[top]
    if len(hints) > 1 or (hints and hints[0] != top):
        materials = ", ".join(EN_GUIDE[label][0] for label in hints)
        return (f"## Confirm the material\nYour description suggests **{materials}**, "
                f"while the photo most resembles **{name}**. Check the material mark on the item or package.")
    basis = ("Your description agrees with the top image prediction." if hints else
             "No material keyword matched. This suggestion is based on the photo.")
    certainty = "Likely category" if scores[top] >= 0.55 else "Closest match (limited visual evidence)"
    return (f"## {certainty} · {name}\n{basis}\n\n"
            f"**Common materials**: {material}. Check the item for its actual material.\n\n"
            f"**Common uses**: {uses}\n\n**Recovery**: {recovery}\n\n**Disposal tip**: {handling}")


def render_language(classifier, samples, english):
    guide = EN_GUIDE if english else GUIDE

    def tr(chinese, english_text):
        return english_text if english else chinese

    def unlock_photo(description):
        # Keep the upload unavailable until the description is recorded.
        description = description.strip()
        if not description:
            raise gr.Error(tr("请输入物品名称或猜测的材质。", "Enter an item name or estimated material."))
        return (description, gr.update(visible=True), None, None, None)

    def lookup(description, image):
        if not description or image is None:
            raise gr.Error(tr("请先确认文字线索，再上传一张照片。", "Confirm the description and upload a photo first."))
        scores = classifier.predict(image)
        return advice(description, scores, english), {guide[label][0]: score for label, score in scores.items()}

    accepted = gr.State("")
    gr.Markdown(tr("# 垃圾分类指南\n把不同材质分开，可以减少油污和杂质对回收材料的污染，帮助纸、玻璃、金属和部分塑料重新进入生产流程。用回收材料替代部分新原料，也有助于节约资源、减少送去填埋或焚烧的垃圾。", "# Waste Sorting Guide\nSorting keeps food residue and other contaminants away from recoverable materials. It helps paper, glass, metal, and some plastics return to production, conserving raw materials and reducing the waste sent to landfill or incineration."), elem_classes="intro")
    with gr.Tabs(selected="guide") as tabs:
        with gr.Tab(tr("垃圾分类科普", "Sorting basics"), id="guide"):
            gr.Markdown(tr(HOME_ZH, HOME_EN))
            gr.Image(
                value=str(ROOT / "assets" / "waste-sorting.webp"),
                label=tr("生活垃圾分类示意图", "Household waste sorting diagram"),
                alt_text=tr("厨余垃圾、可回收物、有害垃圾和其他垃圾示意图",
                            "Examples and collection routes for four types of household waste"),
                interactive=False, buttons=[], elem_classes="sorting-reference",
            )
            start = gr.Button(tr("查看六类图鉴", "Browse the category gallery"), variant="primary")
        with gr.Tab(tr("六类图鉴", "Category gallery"), id="catalog"):
            gr.HTML(tr(
                '<p class="local-notice"><strong>实际投放以当地指引为准。</strong></p>',
                '<p class="local-notice"><strong>Follow local guidance for disposal.</strong></p>',
            ))
            for offset in (0, 3):
                with gr.Row():
                    for label in list(guide)[offset:offset+3]:
                        name, material, uses, recovery, _ = guide[label]
                        with gr.Column(elem_classes="guide-card", variant="panel"):
                            gr.Image(value=str(samples[label][0]), label=tr(f"{name}示例", f"{name} example"),
                                     interactive=False, height=170, elem_classes="guide-photo",
                                     buttons=[])
                            material_label = tr("一般原料", "Typical materials")
                            uses_label = tr("常见用途", "Common uses")
                            recovery_label = tr("分类回收", "Recycling")
                            gr.Markdown(
                                f"### {name}\n**{material_label}**　{material}\n\n"
                                f"**{uses_label}**　{uses}\n\n**{recovery_label}**　{recovery}"
                            )
            gr.Markdown(tr("示例图片来源：[TrashNet 数据集](https://github.com/garythung/trashnet)。", "Example photos: [TrashNet dataset](https://github.com/garythung/trashnet)."))
        with gr.Tab(tr("拍照识别", "Photo lookup"), id="lookup"):
            gr.Markdown(tr("### • 写下你知道的信息", "### • Describe the item"))
            description = gr.Textbox(label=tr("物品名称或推测的材质", "Item name or estimated material"),
                                     placeholder=tr("例如：玻璃果酱瓶、易拉罐、可能是塑料", "For example: glass jam jar, soda can, possibly plastic"))
            confirm = gr.Button(tr("下一步：上传照片", "Next: upload a photo"), variant="primary")
            with gr.Column(visible=False) as photo_step:
                gr.Markdown(tr("### • 上传照片\n尽量让单件物品居中、清晰。", "### • Upload a photo\nCenter one item in a clear photo."))
                photo = gr.Image(type="pil", label=tr("物品照片", "Item photo"), sources=["upload"])
                search = gr.Button(tr("查询分类", "Look up category"), variant="primary")
            result = gr.Markdown(elem_classes="result")
            predictions = gr.Label(label=tr("图像模型前三项", "Top three image predictions"), num_top_classes=3)
    start.click(lambda: gr.update(selected="catalog"), outputs=tabs, api_visibility="private")
    confirm.click(unlock_photo, inputs=description,
                  outputs=[accepted, photo_step, photo, result, predictions], api_visibility="private")
    description.input(lambda: ("", gr.update(visible=False), None, None, None),
                      outputs=[accepted, photo_step, photo, result, predictions], api_visibility="private")
    search.click(lookup, inputs=[accepted, photo], outputs=[result, predictions],
                 api_visibility="private")

def build_demo(model_path, data_dir=DATA_DIR):
    classifier = Classifier(model_path)
    samples = image_files(data_dir)
    with gr.Blocks(title="垃圾分类指南 | Waste Sorting Guide") as demo:
        language = gr.Radio(["中文", "English"], value="中文", label="语言 / Language", elem_id="language-choice")
        with gr.Column(elem_classes="locale-zh") as chinese_view:
            render_language(classifier, samples, english=False)
        with gr.Column(visible=False, elem_classes="locale-en") as english_view:
            render_language(classifier, samples, english=True)

        def switch_language(choice):
            return gr.update(visible=choice == "中文"), gr.update(visible=choice == "English")

        language.change(switch_language, inputs=language, outputs=[chinese_view, english_view],
                        api_visibility="private")
    return demo


def main():
    parser = argparse.ArgumentParser(description="Start the local waste sorting guide.")
    parser.add_argument("--model", type=Path, default=default_model())
    parser.add_argument("--data", type=Path, default=DATA_DIR)
    args = parser.parse_args()
    build_demo(args.model, args.data).launch(
        server_name="127.0.0.1", share=False, css=CSS,
        theme=gr.themes.Soft(primary_hue="emerald", neutral_hue="slate"),
    )


if __name__ == "__main__":
    main()


