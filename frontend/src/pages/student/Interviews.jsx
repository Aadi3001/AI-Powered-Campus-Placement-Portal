import { useEffect, useState } from 'react'
import api from '../../api.js'
import InterviewPlace from '../../components/InterviewPlace.jsx'
import { INTERVIEW_MODES } from '../../constants.js'
import { formatDateTime } from '../../dates.js'

const STATUS_STYLES = {
    SCHEDULED: 'primary',
    COMPLETED: 'success',
    CANCELLED: 'secondary',
}

export default function Interviews() {
    const [items, setItems] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        api.get('/interviews/my/')
            .then((res) => setItems(res.data))
            .catch(() => setError('Could not load your interviews.'))
            .finally(() => setLoading(false))
    }, [])

    if (loading) return <div className="container py-5">Loading...</div>

    return (
        <div className="container py-4" style={{ maxWidth: 760 }}>
            <h1 className="mb-4">My interviews</h1>
            {error && <div className="alert alert-danger">{error}</div>}
            {!error && items.length === 0 && (
                <p className="text-muted">You have no interviews yet.</p>
            )}
            {items.map((i) => (
                <div className="card mb-3" key={i.id}>
                    <div className="card-body">
                        <div className="d-flex justify-content-between align-items-start">
                            <div>
                                <h5 className="card-title mb-1">{i.job_title}</h5>
                                <div className="text-muted">{i.company_name ?? 'Company not listed'}</div>
                            </div>
                            <span className={`badge text-bg-${STATUS_STYLES[i.status]}`}>{i.status}</span>
                        </div>
                        <ul className="list-unstyled mt-3 mb-0">
                            <li><strong>Round:</strong> {i.round_name}</li>
                            <li><strong>When:</strong> {formatDateTime(i.scheduled_at)}</li>
                            <li>
                                <strong>Where:</strong> {INTERVIEW_MODES[i.mode]} ·{' '}
                                <InterviewPlace text={i.location_or_link} />
                            </li>
                            {i.notes && <li><strong>Notes:</strong> {i.notes}</li>}
                        </ul>
                    </div>
                </div>
            ))}
        </div>
    )
}