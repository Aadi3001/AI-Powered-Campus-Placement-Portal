import { useEffect, useState } from 'react'
import api from '../../api.js'
import { errorText } from '../../errors.js'

export default function TpoJobs() {
    const [rows, setRows] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        api.get('/tpo/jobs/')
            .then((res) => setRows(res.data))
            .catch(() => setError('Could not load the jobs.'))
            .finally(() => setLoading(false))
    }, [])

    const setActive = async (row, isActive) => {
        setError('')
        try {
            const res = await api.patch(`/tpo/jobs/${row.id}/`, { is_active: isActive })
            setRows((prev) => prev.map((r) => (r.id === row.id ? res.data : r)))
        } catch (err) {
            setError(errorText(err, 'Could not update the job.'))
        }
    }

    const close = (row) => {
        if (window.confirm('Close this job? Students will no longer be able to apply.')) {
            setActive(row, false)
        }
    }

    if (loading) return <div className="container py-5">Loading...</div>

    return (
        <div className="container py-4">
            <h1 className="mb-4">Jobs</h1>
            {error && <div className="alert alert-danger">{error}</div>}
            <table className="table align-middle">
                <thead>
                    <tr>
                        <th>Job</th>
                        <th>Company</th>
                        <th>Recruiter</th>
                        <th className="text-end">Applicants</th>
                        <th className="text-end">Selected</th>
                        <th>Status</th>
                        <th></th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((r) => (
                        <tr key={r.id}>
                            <td>
                                {r.title}
                                <div className="text-muted small">{r.location}</div>
                            </td>
                            <td>{r.company_name ?? '—'}</td>
                            <td>{r.recruiter_name || '—'}</td>
                            <td className="text-end">{r.applicants}</td>
                            <td className="text-end">{r.selected}</td>
                            <td>
                                <span className={`badge text-bg-${r.is_active ? 'success' : 'secondary'}`}>
                                    {r.is_active ? 'Open' : 'Closed'}
                                </span>
                            </td>
                            <td>
                                {r.is_active ? (
                                    <button className="btn btn-outline-danger btn-sm" onClick={() => close(r)}>
                                        Close
                                    </button>
                                ) : (
                                    <button
                                        className="btn btn-outline-success btn-sm"
                                        onClick={() => setActive(r, true)}
                                    >
                                        Reopen
                                    </button>
                                )}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    )
}