import { useEffect, useState } from 'react'
import api from '../../api.js'
import { errorText } from '../../errors.js'

export default function Recruiters() {
    const [rows, setRows] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        api.get('/tpo/recruiters/')
            .then((res) => setRows(res.data))
            .catch(() => setError('Could not load the recruiters.'))
            .finally(() => setLoading(false))
    }, [])

    const setVerified = async (row, verified) => {
        setError('')
        try {
            const res = await api.patch(`/tpo/recruiters/${row.id}/`, { is_verified: verified })
            setRows((prev) => prev.map((r) => (r.id === row.id ? res.data : r)))
        } catch (err) {
            setError(errorText(err, 'Could not update the recruiter.'))
        }
    }

    const suspend = (row) => {
        if (window.confirm('Suspend this recruiter? They will not be able to post new jobs.')) {
            setVerified(row, false)
        }
    }

    if (loading) return <div className="container py-5">Loading...</div>

    const pending = rows.filter((r) => !r.is_verified).length

    return (
        <div className="container py-4">
            <h1 className="mb-3">Recruiters</h1>
            {pending > 0 && (
                <div className="alert alert-warning">
                    {pending} recruiter{pending > 1 ? 's are' : ' is'} waiting for approval.
                </div>
            )}
            {error && <div className="alert alert-danger">{error}</div>}
            <table className="table align-middle">
                <thead>
                    <tr>
                        <th>Recruiter</th>
                        <th>Company</th>
                        <th>Account</th>
                        <th>Jobs</th>
                        <th>Status</th>
                        <th></th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((r) => (
                        <tr key={r.id}>
                            <td>
                                {r.full_name || r.username}
                                <div className="text-muted small">{r.designation}</div>
                            </td>
                            <td>{r.company_name ?? <span className="text-muted">Not set</span>}</td>
                            <td>
                                {r.username}
                                <div className="text-muted small">{r.email}</div>
                            </td>
                            <td>{r.job_count}</td>
                            <td>
                                <span className={`badge text-bg-${r.is_verified ? 'success' : 'warning'}`}>
                                    {r.is_verified ? 'Verified' : 'Waiting'}
                                </span>
                            </td>
                            <td>
                                {r.is_verified ? (
                                    <button
                                        className="btn btn-outline-danger btn-sm"
                                        onClick={() => suspend(r)}
                                    >
                                        Suspend
                                    </button>
                                ) : (
                                    <button
                                        className="btn btn-success btn-sm"
                                        onClick={() => setVerified(r, true)}
                                    >
                                        Approve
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