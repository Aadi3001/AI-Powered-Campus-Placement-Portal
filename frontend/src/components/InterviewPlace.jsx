// Shows where an interview takes place. Only http(s) addresses become links.
export default function InterviewPlace({ text }) {
    if (!text) return <span className="text-muted">Details to follow</span>
    if (/^https?:\/\//i.test(text)) {
        return (
            <a href={text} target="_blank" rel="noreferrer">
                Join link
            </a>
        )
    }
    return <span>{text}</span>
}