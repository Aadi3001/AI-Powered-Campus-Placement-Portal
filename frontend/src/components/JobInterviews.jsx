import { useCallback, useEffect, useState } from 'react'
import api from '../api.js'
import { errorText } from '../errors.js'
import { INTERVIEW_MODES } from '../constants.js'
import { formatDateTime, localInputValue } from '../dates.js'
import InterviewPlace from './InterviewPlace.jsx'

const STATUS_STYLES = {
    SCHEDULED: 'primary',
    COMPLETED: 'success',
    CANCELLED: 'secondary',
}

export default function JobInterviews({ jobId, refreshKey }) {
    const [items, setItems] = useState([])
    const [error, setError] = useState('')
    const [editingId, setEditingId] = useState(null)
    const [newTime, setNewTime] = useState('')

    const load = useCallback(() => {
        api.get(`/interviews/jobs/${jobId}/`)
            .then((res) => setItems(res.data))
            .catch(() => setError('Could not load the interviews.'))
    }, [jobId])

    // Reload when the job changes, or when the parent bumps refreshKey
    useEffect(() => {
        load()
    }, [load, refreshKey])

    const update = async (id, changes) => {
        setError('')
        try {
            await api.patch(`/interviews/${id}/`, changes)
            setEditingId(null)
            setNewTime('')
            load()
        } catch (err) {
            setError(errorText(err, 'Could not update the interview.'))
        }
    }

    const cancelInterview = (id) => {
        if (window.confirm('Cancel this interview? The student will be notified.')) {
            update(id, { status: 'CANCELLED' })
        }
    }

    return (
        <div>
            {error && <div className="alert alert-danger">{error}</div>}
            {items.length === 0 ? (
                <p className="text-muted">No interviews scheduled yet.</p>
            ) : (
                <table className="table align-middle">
                    <thead>
                        <tr>
                            <th>Candidate</th>
                            <th>Round</th>
                            <th>When</th>
                            <th>Where</th>
                            <th>Status</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody>
                        {items.map((i) => (
                            <tr key={i.id}>
                                <td>{i.student_name || 'Student'}</td>
                                <td>{i.round_name}</td>
                                <td>
                                    {formatDateTime(i.scheduled_at)}
                                    {editingId === i.id && (
                                        <div className="d-flex gap-2 mt-2">
                                            <input
                                                type="datetime-local"
                                                className="form-control form-control-sm"
                                                min={localInputValue(new Date())}
                                                value={newTime}
                                                onChange={(e) => setNewTime(e.target.value)}
                                            />
                                            <button
                                                className="btn btn-primary btn-sm"
                                                disabled={!newTime}
                                                onClick={() =>
                                                    update(i.id, { scheduled_at: new Date(newTime).toISOString() })
                                                }
                                            >
                                                Save
                                            </button>
                                        </div>
                                    )}
                                </td>
                                <td>
                                    {INTERVIEW_MODES[i.mode]} · <InterviewPlace text={i.location_or_link} />
                                </td>
                                <td>
                                    <span className={`badge text-bg-${STATUS_STYLES[i.status]}`}>
                                        {i.status}
                                    </span>
                                </td>
                                <td className="text-nowrap">
                                    {i.status === 'SCHEDULED' && (
                                        <>
                                            <button
                                                className="btn btn-outline-secondary btn-sm me-1"
                                                onClick={() => {
                                                    setEditingId(editingId === i.id ? null : i.id)
                                                    setNewTime('')
                                                }}
                                            >
                                                Reschedule
                                            </button>
                                            <button
                                                className="btn btn-outline-success btn-sm me-1"
                                                onClick={() => update(i.id, { status: 'COMPLETED' })}
                                            >
                                                Complete
                                            </button>
                                            <button
                                                className="btn btn-outline-danger btn-sm"
                                                onClick={() => cancelInterview(i.id)}
                                            >
                                                Cancel
                                            </button>
                                        </>
                                    )}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    )
}