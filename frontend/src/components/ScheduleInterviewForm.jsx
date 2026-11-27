import { useState } from 'react'
import api from '../api.js'
import { errorText } from '../errors.js'
import { INTERVIEW_MODES } from '../constants.js'
import { localInputValue } from '../dates.js'

export default function ScheduleInterviewForm({ applicationId, candidate, onDone, onCancel }) {
    const [form, setForm] = useState({
        round_name: 'Technical',
        scheduled_at: '',
        mode: 'ONLINE',
        location_or_link: '',
        notes: '',
    })
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState('')

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        setBusy(true)
        try {
            await api.post('/interviews/schedule/', {
                application: applicationId,
                ...form,
                // The picker is in local time; the ISO string carries the exact moment
                scheduled_at: new Date(form.scheduled_at).toISOString(),
            })
            onDone()
        } catch (err) {
            setError(errorText(err, 'Could not schedule the interview.'))
        } finally {
            setBusy(false)
        }
    }

    return (
        <form onSubmit={handleSubmit} className="card card-body bg-light">
            <h6 className="mb-3">Schedule an interview with {candidate}</h6>
            {error && <div className="alert alert-danger py-2">{error}</div>}
            <div className="row g-2 mb-2">
                <div className="col-md-4">
                    <label className="form-label small" htmlFor="round_name">Round</label>
                    <input
                        id="round_name"
                        name="round_name"
                        className="form-control form-control-sm"
                        value={form.round_name}
                        onChange={handleChange}
                        required
                    />
                </div>
                <div className="col-md-4">
                    <label className="form-label small" htmlFor="scheduled_at">Date and time</label>
                    <input
                        id="scheduled_at"
                        name="scheduled_at"
                        type="datetime-local"
                        className="form-control form-control-sm"
                        min={localInputValue(new Date())}
                        value={form.scheduled_at}
                        onChange={handleChange}
                        required
                    />
                </div>
                <div className="col-md-4">
                    <label className="form-label small" htmlFor="mode">Mode</label>
                    <select
                        id="mode"
                        name="mode"
                        className="form-select form-select-sm"
                        value={form.mode}
                        onChange={handleChange}
                    >
                        {Object.entries(INTERVIEW_MODES).map(([code, label]) => (
                            <option key={code} value={code}>{label}</option>
                        ))}
                    </select>
                </div>
            </div>
            <div className="mb-2">
                <label className="form-label small" htmlFor="location_or_link">
                    Meeting link or address
                </label>
                <input
                    id="location_or_link"
                    name="location_or_link"
                    className="form-control form-control-sm"
                    value={form.location_or_link}
                    onChange={handleChange}
                />
            </div>
            <div className="mb-3">
                <label className="form-label small" htmlFor="notes">Notes for the candidate (optional)</label>
                <textarea
                    id="notes"
                    name="notes"
                    rows="2"
                    className="form-control form-control-sm"
                    value={form.notes}
                    onChange={handleChange}
                />
            </div>
            <div className="d-flex gap-2">
                <button className="btn btn-primary btn-sm" disabled={busy}>
                    {busy ? 'Scheduling...' : 'Schedule'}
                </button>
                <button type="button" className="btn btn-outline-secondary btn-sm" onClick={onCancel}>
                    Cancel
                </button>
            </div>
        </form>
    )
}