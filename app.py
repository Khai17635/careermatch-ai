"""Streamlit entry point. Run from the repository root."""

import json
import os
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from careermatch import charts
from careermatch.analysis import analyze, compare, export_report, roadmap
from careermatch.demo import OPENINGS, RESUME, VI_RESUME
from careermatch.documents import parse
from careermatch.engine import Job, Match, rank
from careermatch.history import History
from careermatch.style import CSS

st.set_page_config(page_title="CareerMatch AI", page_icon=":material/work:", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
state = st.session_state
state.setdefault("page", 0)
state.setdefault("extra", [])
state.setdefault("generation", 0)
state.setdefault("hours_value", 5)
state.setdefault("allow_history", False)
state.setdefault("selected", 0)
state.setdefault("own", False)
state.setdefault("cv", "")
state.setdefault("version", "")
state.setdefault("algorithm", "hybrid")

with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="mark">↗</span> CareerMatch AI</div>',
        unsafe_allow_html=True,
    )
    language = st.selectbox(
        "Language / Ngôn ngữ",
        ["English", "Tiếng Việt"],
        key="ui_language",
        label_visibility="collapsed",
    )
lang = "vi" if language == "Tiếng Việt" else "en"


def t(en: str, vi: str) -> str:
    return vi if lang == "vi" else en


pages = [
    t("Resume Analyzer", "Phân tích CV"),
    t("Job Matching", "Đối sánh công việc"),
    t("Job Recommendations", "Gợi ý việc làm"),
    t("Skill Gap Analysis", "Khoảng trống kỹ năng"),
    t("Career Roadmap", "Lộ trình học tập"),
    t("Resume Comparison", "So sánh CV"),
    t("Evaluation Dashboard", "Đánh giá mô hình"),
    t("Settings & History", "Cài đặt và lịch sử"),
]
icons = [
    "description",
    "track_changes",
    "work_outline",
    "donut_large",
    "route",
    "compare",
    "analytics",
    "settings",
]
methods = {
    "hybrid": t("Hybrid", "Kết hợp"),
    "keyword": t("Keyword", "Từ khóa"),
    "tfidf": "TF-IDF",
    "semantic": t("Semantic", "Ngữ nghĩa"),
    "hybrid_semantic": t("Hybrid + semantic", "Kết hợp + ngữ nghĩa"),
}
components = {
    "keyword": t("Keyword coverage", "Độ phủ từ khóa"),
    "tfidf": "TF-IDF · cosine",
    "semantic": t("Semantic · cosine", "Ngữ nghĩa · cosine"),
}
required = t("Required", "Bắt buộc")
preferred = t("Preferred", "Ưu tiên")
matched = t("Matched", "Đã có")
missing = t("Missing", "Còn thiếu")
types = ["pdf", "docx", "txt"]


def eyebrow(label: str) -> None:
    st.markdown(f'<div class="eyebrow">{escape(label.upper())}</div>', unsafe_allow_html=True)


def chips(values: list[str], kind: str = "") -> None:
    html = "".join(f'<span class="pill {kind}">{escape(v)}</span>' for v in values)
    st.markdown(html or "—", unsafe_allow_html=True)


def read(file) -> str:
    try:
        return parse(file.name, file.getvalue())
    except ValueError as exc:
        st.error(
            t(
                str(exc),
                "Không đọc được tệp. Dùng TXT, DOCX hoặc PDF có văn bản, tối đa 30 trang và 5 MiB.",
            )
        )
        st.stop()


def history() -> History:
    return History(Path(os.getenv("CAREERMATCH_DB", "private/history.sqlite3")))


def go(i: int) -> None:
    state.page = i


def clear() -> None:
    generation = state.generation + 1
    language_value = state.ui_language
    state.clear()
    state.generation = generation
    state.ui_language = language_value
    state.own = True


with st.sidebar:
    eyebrow(t("Workspace", "Không gian làm việc"))
    for i, label in enumerate(pages):
        st.button(
            label,
            key=f"nav{i}",
            icon=f":material/{icons[i]}:",
            width="stretch",
            type="primary" if state.page == i else "tertiary",
            on_click=go,
            args=(i,),
        )
    st.divider()
    eyebrow(t("Analysis method", "Phương pháp"))
    state.algorithm = st.selectbox(
        "Method",
        list(methods),
        index=list(methods).index(state.algorithm),
        format_func=methods.get,
        label_visibility="collapsed",
    )
    st.caption(t("Local processing  •  CPU only", "Xử lý cục bộ  •  Chỉ dùng CPU"))
    st.caption(
        t(
            "Heuristic scores, never hiring probabilities or official ATS scores.",
            "Điểm tham khảo, không phải xác suất tuyển dụng hay điểm ATS chính thức.",
        )
    )
    st.button(
        t("Clear session", "Xóa phiên làm việc"), on_click=clear, icon=":material/delete_outline:"
    )

page = state.page
method = state.algorithm
eyebrow(t("Career workspace", "Không gian nghề nghiệp") + f"   /   0{page + 1}")
st.title(pages[page])
subtitles = [
    t(
        "Review extracted skills and the evidence behind them.",
        "Xem kỹ năng đã nhận diện và minh chứng trong CV.",
    ),
    t(
        "See how your skills line up with a specific role.",
        "Xem kỹ năng của bạn phù hợp với vị trí đã chọn đến đâu.",
    ),
    t(
        "Compare the openings in your workspace by skill fit.",
        "Xếp hạng các vị trí theo mức độ phù hợp kỹ năng.",
    ),
    t(
        "Separate essential gaps from useful extras.",
        "Phân biệt kỹ năng bắt buộc và kỹ năng ưu tiên còn thiếu.",
    ),
    t(
        "Turn missing skills into a weekly practice schedule.",
        "Lập kế hoạch luyện tập theo tuần cho kỹ năng còn thiếu.",
    ),
    t(
        "Check two versions against the same requirements.",
        "Đối chiếu hai phiên bản với cùng yêu cầu.",
    ),
    t(
        "Compare methods on held-out fictional examples.",
        "So sánh phương pháp trên tập dữ liệu tổng hợp độc lập.",
    ),
    t(
        "Manage local summaries and session privacy.",
        "Quản lý lịch sử cục bộ và quyền riêng tư trong phiên.",
    ),
]
st.markdown(f'<p class="sub">{subtitles[page]}</p>', unsafe_allow_html=True)


def evaluation() -> None:
    file = Path(__file__).parent / "reports/benchmark.json"
    if not file.exists():
        st.info(
            t(
                "Run python -m evaluation.benchmark to generate results.",
                "Chạy python -m evaluation.benchmark để tạo kết quả.",
            )
        )
        return
    data = json.loads(file.read_text(encoding="utf8"))
    st.info(
        t(
            "Synthetic evaluation only. These results do not establish real-world effectiveness.",
            "Chỉ dùng dữ liệu tổng hợp. Kết quả chưa chứng minh hiệu quả trong thực tế.",
        )
    )
    rows = data["results"]
    metric = st.selectbox(
        t("Metric", "Chỉ số"),
        [
            "NDCG@3",
            "MRR",
            "Precision@3",
            "Recall@3",
            "Precision",
            "Recall",
            "F1",
            "ms/query",
            "Peak MiB",
        ],
    )
    frame = pd.DataFrame(rows).set_index("method")
    with st.container(border=True, key=f"panel{page}"):
        st.subheader(metric)
        st.plotly_chart(
            charts.bars(
                [methods[m] for m in frame.index],
                frame[metric].tolist(),
                1 if metric not in ("ms/query", "Peak MiB") else frame[metric].max() * 1.08,
                minimize=metric in ("ms/query", "Peak MiB"),
            ),
            width="stretch",
        )
    st.dataframe(frame.rename(index=methods), width="stretch")
    st.caption(f"{data['queries']} × {data['jobs']} · {data['platform']} · {data['python']}")
    st.download_button(
        t("Download results", "Tải kết quả"),
        file.read_bytes(),
        "benchmark.json",
        "application/json",
    )


def settings() -> None:
    st.write(
        t(
            "Files are analyzed in the local session. Clearing resets inputs. Downloads remain on your device.",
            "Tệp được xử lý trong phiên cục bộ. Xóa phiên sẽ đặt lại đầu vào. Tệp tải xuống vẫn ở trên máy.",
        )
    )
    state.allow_history = st.toggle(
        t("Enable manual history saving", "Cho phép lưu lịch sử thủ công"),
        value=state.allow_history,
    )
    st.caption(
        t(
            "Save on Job Matching. Only time, method, score and skill counts are stored in SQLite.",
            "Lưu tại Đối sánh công việc. SQLite chỉ lưu thời điểm, phương pháp, điểm và số kỹ năng.",
        )
    )
    if not Path(os.getenv("CAREERMATCH_DB", "private/history.sqlite3")).exists():
        st.info(t("No local summaries yet.", "Chưa có lịch sử cục bộ."))
        return
    store = history()
    rows = store.rows()
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        row_id = st.selectbox(t("Summary ID", "Mã bản ghi"), [row["id"] for row in rows])
        if st.button(t("Delete selected summary", "Xóa bản ghi đã chọn")):
            store.delete(row_id)
            st.rerun()
        confirm = st.checkbox(
            t("I want to delete all saved summaries", "Tôi muốn xóa toàn bộ lịch sử đã lưu")
        )
        if st.button(t("Delete all", "Xóa tất cả"), disabled=not confirm):
            store.delete(None)
            st.rerun()
    else:
        st.info(t("History is empty.", "Lịch sử trống."))


if page >= 6:
    (evaluation if page == 6 else settings)()
    st.stop()


def editor() -> None:
    with st.expander(
        t("Upload or edit resume", "Tải lên hoặc sửa CV"), expanded=state.own and not state.cv
    ):
        file = st.file_uploader(
            t("Resume · PDF, DOCX or TXT", "CV · PDF, DOCX hoặc TXT"),
            types,
            key=f"file{state.generation}",
        )
        if file is not None and st.button(t("Read file", "Đọc tệp")):
            state.cv = read(file)
            state.own = True
            state.generation += 1
            st.rerun()
        with st.form("editor"):
            draft = st.text_area(
                t("Paste or edit text", "Dán hoặc sửa văn bản"),
                state.cv,
                height=180,
                max_chars=60000,
                key=f"draft{state.generation}",
            )
            if (
                st.form_submit_button(t("Use this resume", "Dùng CV này"), type="primary")
                and draft.strip()
            ):
                state.cv = draft.strip()
                state.own = True
                st.rerun()
        if state.own and st.button(t("Return to example", "Quay lại mẫu")):
            state.own = False
            state.selected = 0
            st.rerun()


def job_editor() -> None:
    with st.expander(
        t("Import or add jobs", "Nhập hoặc thêm việc làm"), expanded=state.own and not state.extra
    ):
        files = st.file_uploader(
            t("Job descriptions · one file per role", "Mô tả công việc · mỗi tệp một vị trí"),
            types,
            accept_multiple_files=True,
            key=f"jobs{state.generation}",
        )
        if files and st.button(t("Import files", "Nhập tệp")):
            if len(files) + len(state.extra) > 44:
                st.error(t("Limit of 44 custom roles.", "Giới hạn 44 vị trí tự thêm."))
            else:
                state.selected = len(state.extra)
                state.extra.extend([Job(Path(f.name).stem[:120], read(f)) for f in files])
                state.generation += 1
                st.rerun()
        with st.form("newrole", clear_on_submit=True):
            title = st.text_input(t("Role title", "Tên vị trí"), max_chars=120)
            jd = st.text_area(
                t("Description", "Mô tả"),
                placeholder=t(
                    "Required: SQL, Python\nPreferred: Git", "Yêu cầu: SQL, Python\nƯu tiên: Git"
                ),
                max_chars=60000,
            )
            if st.form_submit_button(t("Add role", "Thêm vị trí"), disabled=len(state.extra) >= 44):
                if title.strip() and jd.strip():
                    state.selected = len(state.extra)
                    state.extra.append(Job(title.strip(), jd.strip()))
                    st.rerun()
                st.error(t("Provide both fields.", "Cần nhập cả hai trường."))
        if state.extra and st.button(t("Remove all imported jobs", "Xóa các vị trí đã thêm")):
            state.extra = []
            state.selected = 0
            state.generation += 1
            st.rerun()


editor()
resume = state.cv if state.own else VI_RESUME if lang == "vi" else RESUME
if not resume:
    st.info(t("Add a resume to continue.", "Thêm CV để tiếp tục."))
    st.stop()
if page:
    job_editor()
jobs = state.extra + ([] if state.own else OPENINGS)
info = analyze(resume, lang)
if page and not jobs:
    st.info(t("Add a job to start matching.", "Thêm vị trí để bắt đầu đối sánh."))
    st.stop()
if not state.own:
    st.caption(t("DEMO  /  Fictional resume and example roles", "BẢN MẪU  /  CV và vị trí giả lập"))
if not info["skills"]:
    st.warning(
        t(
            "No catalog skills found. Check the extracted text.",
            "Chưa tìm thấy kỹ năng trong danh mục. Hãy kiểm tra văn bản.",
        )
    )


def analyzer() -> None:
    checks = info["checks"]
    a, b, c = st.columns(3)
    a.metric(t("Detected skills", "Kỹ năng nhận diện"), len(info["skills"]), border=True)
    b.metric(
        t("Skills in work samples", "Kỹ năng có minh chứng"),
        len(info["evidenced_skills"]),
        border=True,
    )
    c.metric(
        t("Evidence checks", "Tiêu chí đạt"), f"{sum(checks.values())} / {len(checks)}", border=True
    )
    with st.container(border=True, key=f"panel{page}"):
        st.subheader(t("Skill inventory", "Danh sách kỹ năng"))
        chips(info["skills"])
        st.caption(t("Mentioned in experience or projects", "Có trong kinh nghiệm hoặc dự án"))
        chips(info["evidenced_skills"], "base")
    left, right = st.columns([1.15, 1])
    with left.container(border=True, key="panelSections"):
        st.subheader(t("Extracted sections", "Nội dung trích xuất"))
        for (_name, text), label in zip(
            info["sections"].items(),
            [
                t("Education", "Học vấn"),
                t("Experience", "Kinh nghiệm"),
                t("Projects", "Dự án"),
                t("Skills", "Kỹ năng"),
            ],
            strict=True,
        ):
            st.caption(label)
            st.text(text or "—")
    with right.container(border=True, key="panelReview"):
        st.subheader(t("Resume review", "Nhận xét CV"))
        for key, label in zip(
            checks,
            [
                t("Education", "Học vấn"),
                t("Experience", "Kinh nghiệm"),
                t("Projects", "Dự án"),
                t("Skill list", "Danh sách kỹ năng"),
                t("Measurable outcome", "Kết quả định lượng"),
                t("Applied skill", "Kỹ năng áp dụng"),
            ],
            strict=True,
        ):
            st.write(("🟢  " if checks[key] else "⚪  ") + label)
        st.divider()
        for tip in info["suggestions"]:
            st.write(tip)
        if not info["suggestions"]:
            st.write(
                t(
                    "All cues detected. Verify every claim and number.",
                    "Đã có đủ dấu hiệu. Hãy xác minh từng thông tin và số liệu.",
                )
            )
    with st.expander(t("View source text", "Xem văn bản gốc")):
        st.text(resume)


def recommendations() -> None:
    ranked = rank(resume, jobs, method)
    with st.container(border=True, key=f"panel{page}"):
        st.subheader(t("Skill fit by role", "Độ phù hợp theo vị trí"))
        st.plotly_chart(
            charts.bars(
                [f"{i + 1}. {escape(m.title[:45])}" for i, m in enumerate(ranked[:10])],
                [m.score for m in ranked[:10]],
            ),
            width="stretch",
        )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    t("Role", "Vị trí"): m.title,
                    t("Score", "Điểm"): m.score,
                    t("Required gaps", "Thiếu bắt buộc"): ", ".join(m.missing_required) or "—",
                    t("Preferred gaps", "Thiếu ưu tiên"): ", ".join(m.missing_preferred) or "—",
                }
                for m in ranked
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    st.download_button(
        t("Export ranking", "Tải xếp hạng"),
        json.dumps([m.export() for m in ranked], ensure_ascii=False, indent=2),
        "ranking.json",
        "application/json",
    )


def breakdown(m: Match) -> None:
    for col, label, req, pref, kind in zip(
        st.columns(2),
        [matched, missing],
        [m.matched_required, m.missing_required],
        [m.matched_preferred, m.missing_preferred],
        ["", "gap"],
        strict=True,
    ):
        with col.container(border=True, key=f"panel{kind}"):
            st.subheader(f"{label}  ·  {len(req) + len(pref)}")
            st.caption(required)
            chips(req, kind)
            st.caption(preferred)
            chips(pref, kind)


def matching(m: Match) -> None:
    with st.container(border=True, key=f"panel{page}"):
        left, right = st.columns([1, 1.9], vertical_alignment="center")
        left.plotly_chart(
            charts.ring(m.score, t("out of 100", "trên 100")),
            config={"displayModeBar": False},
            width="stretch",
        )
        with right:
            st.subheader(t("Score breakdown", "Thành phần điểm"))
            for key, value in m.components.items():
                st.markdown(
                    f"**{components[key]}**　 ·　 {m.weights[key]:.0%} 　→　 **{value:.1f}**"
                )
                st.progress(min(1.0, value / 100))
            st.caption(
                t(
                    "Each required skill counts twice in keyword coverage.",
                    "Mỗi kỹ năng bắt buộc có trọng số gấp đôi khi tính độ phủ từ khóa.",
                )
            )
    breakdown(m)
    with st.expander(t("Job description and scoring details", "Mô tả công việc và cách tính")):
        st.text(job.description)
        st.write(
            t(
                "The final score sums each component multiplied by its weight. Cosine compares normalized skill lists. A missing skill means it was not detected in this text.",
                "Điểm tổng bằng tổng điểm thành phần nhân trọng số. Cosine so sánh hai danh sách kỹ năng chuẩn hóa. Kỹ năng còn thiếu là kỹ năng chưa được nhận diện trong văn bản.",
            )
        )
    data = export_report(m, info, state.hours_value, lang)
    st.download_button(
        t("Export report · JSON", "Xuất báo cáo · JSON"),
        json.dumps(data, ensure_ascii=False, indent=2),
        "match.json",
        "application/json",
        icon=":material/download:",
    )
    if state.allow_history and st.button(t("Save summary locally", "Lưu tóm tắt cục bộ")):
        history().save(m)
        st.success(t("Saved.", "Đã lưu."))


def gap_page(m: Match) -> None:
    with st.container(border=True, key=f"panel{page}"):
        st.subheader(t("Coverage by priority", "Độ phủ theo mức ưu tiên"))
        st.plotly_chart(charts.gaps(m, [matched, missing], [required, preferred]), width="stretch")
    breakdown(m)
    st.button(pages[4], on_click=go, args=(4,), type="primary")


def plan(m: Match) -> None:
    state.hours_value = st.slider(
        t("Hours available per week", "Số giờ mỗi tuần"), 1, 40, state.hours_value
    )
    items = roadmap(m, state.hours_value, lang)
    if not items:
        st.info(
            t(
                "No detected gaps. Verify the job requirements manually.",
                "Không có khoảng trống được nhận diện. Hãy kiểm tra lại yêu cầu.",
            )
        )
        return
    st.caption(
        t(
            "Practice estimates only. Adjust the pace to your background.",
            "Thời gian luyện tập ước tính. Điều chỉnh theo kiến thức của bạn.",
        )
    )
    for item in items:
        with st.container(border=True, key=f"panel{item['skill']}"):
            eyebrow(
                f"{t('Week', 'Tuần')} {item['start_week']}–{item['end_week']}   /   {required if item['priority'] == 'required' else preferred}   ·   {item['hours']} h"
            )
            st.subheader(item["skill"])
            st.write(item["practice"])


def revision() -> None:
    second = st.file_uploader(
        t("Upload version B", "Tải phiên bản B"), types, key=f"version{state.generation}"
    )
    draft = st.text_area(
        t("Or paste version B", "Hoặc dán phiên bản B"), state.version, height=160, max_chars=60000
    )
    state.version = draft
    text = read(second) if second else draft
    if not text.strip():
        st.info(
            t(
                "Version A is the active resume. Add version B to see changes.",
                "Phiên bản A là CV hiện tại. Thêm phiên bản B để xem thay đổi.",
            )
        )
        return
    diff = compare(resume, text, job, method)
    a, b = st.columns(2)
    a.metric("A", diff["before"]["score"], border=True)
    b.metric("B", diff["after"]["score"], delta=f"{diff['delta']:+.2f}", border=True)
    st.subheader(t("Added skills", "Kỹ năng thêm"))
    chips(diff["added"])
    st.subheader(t("Removed skills", "Kỹ năng bỏ"))
    chips(diff["removed"], "gap")
    st.download_button(
        t("Export comparison", "Tải so sánh"),
        json.dumps(diff, ensure_ascii=False, indent=2),
        "comparison.json",
        "application/json",
    )


try:
    if page == 0:
        analyzer()
    elif page == 2:
        recommendations()
    else:
        state.selected = st.selectbox(
            t("Target role", "Vị trí mục tiêu"),
            range(len(jobs)),
            index=min(state.selected, len(jobs) - 1),
            format_func=lambda i: f"{i + 1:02}   ·   {jobs[i].title}",
        )
        job = jobs[state.selected]
        result = rank(resume, [job], method)[0]
        if not any(
            (
                result.missing_required,
                result.matched_required,
                result.missing_preferred,
                result.matched_preferred,
            )
        ):
            st.warning(
                t(
                    "No job skills recognized. A zero score is uninformative.",
                    "Không nhận diện được kỹ năng trong mô tả. Điểm 0 không có giá trị đánh giá.",
                )
            )
        if page == 5:
            revision()
        else:
            {1: matching, 3: gap_page, 4: plan}[page](result)
except RuntimeError as exc:
    st.error(t(str(exc), "Cần cài tùy chọn semantic và chạy scripts/download_model.py."))
except ValueError:
    st.error(t("Check the document text and its length.", "Kiểm tra văn bản và độ dài tài liệu."))
