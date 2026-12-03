import { useEffect, useState } from 'react'
import api from '../../api.js'
import { BRANCHES } from '../../constants.js'

const PAGE_SIZE = 25
const BRANCH_LABELS = Object.fromEntries(BRANCHES)

export default function Students() {
    const [rows, setRows] = useState([])
    const [search, setSearch] = useState('')
    const [branch, setBranch] = useState('')
    const [visible, setVisible] = useState(PAGE_SIZE)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        // Wait 300 ms after the last change before asking the server
        const timer = setTimeout(() => {
            api.get('/tpo/students/', { params: { search, branch } })
                .then((res) => {
                    setRows(res.data)
                    setVisible(PAGE_SIZE)
                    setError('')
                })
                .catch(() => setError('Could not load the students.'))
                .finally(() => setLoading(false))
        }, 300)
        return () => clearTimeout(timer)
    }, [search, branch])

    return (
        <div className="container py-4">
            <h1 className="mb-4">Students</h1>

            <div className="row g-2 mb-3">
                <div className="col-md-6">
                    <input
                        className="form-control"
                        placeholder="Search by name or username"
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                    />
                </div>
                <div className="col-md-4">
                    <select
                        className="form-select"
                        value={branch}
                        onChange={(e) => setBranch(e.target.value)}
                    >
                        <option value="">All branches</option>
                        {BRANCHES.map(([code, label]) => (
                            <option key={code} value={code}>{label}</option>
                        ))}
                    </select>
                </div>
            </div>

            {error && <div className="alert alert-danger">{error}</div>}
            {loading && <p className="text-muted">Loading...</p>}
            {!loading && !error && rows.length === 0 && (
                <p className="text-muted">No students match.</p>
            )}

            {rows.length > 0 && (
                <>
                    <table className="table align-middle">
                        <thead>
                            <tr>
                                <th>Student</th>
                                <th>Branch</th>
                                <th>CGPA</th>
                                <th>Graduation</th>
                                <th className="text-end">Applications</th>
                                <th className="text-end">Selected</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows.slice(0, visible).map((s) => (
                                <tr key={s.id}>
                                    <td>
                                        {s.full_name || s.username}
                                        <div className="text-muted small">{s.username}</div>
                                    </td>
                                    <td>{BRANCH_LABELS[s.branch] ?? <span className="text-muted">Not set</span>}</td>
                                    <td>{s.cgpa ?? '—'}</td>
                                    <td>{s.graduation_year ?? '—'}</td>
                                    <td className="text-end">{s.application_count}</td>
                                    <td className="text-end">
                                        {s.selection_count > 0 ? (
                                            <span className="badge text-bg-success">{s.selection_count}</span>
                                        ) : (
                                            0
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                    {visible < rows.length && (
                        <button
                            className="btn btn-outline-secondary"
                            onClick={() => setVisible((v) => v + PAGE_SIZE)}
                        >
                            Show more ({rows.length - visible} remaining)
                        </button>
                    )}
                    <p className="text-muted small mt-2">
                        Showing {Math.min(visible, rows.length)} of {rows.length}.
                    </p>
                </>
            )}
        </div>
    )
}