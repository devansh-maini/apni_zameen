import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
    Ticket,
    Clock,
    CheckCircle2,
    AlertTriangle,
    User,
    Phone,
    MapPin,
    MessageSquare,
    Filter,
    RefreshCw,
    ChevronRight
} from 'lucide-react'
import { Button } from '../ui/Button'
import { Badge } from '../ui/Badge'
import { cn } from '../../lib/utils'
import { api } from '../../services/api'

/**
 * Admin page for managing citizen tickets
 */
export function TicketManagement() {
    const [tickets, setTickets] = useState([])
    const [stats, setStats] = useState(null)
    const [loading, setLoading] = useState(true)
    const [selectedTicket, setSelectedTicket] = useState(null)
    const [filter, setFilter] = useState({ status: '', priority: '' })

    const fetchTickets = async () => {
        setLoading(true)
        try {
            const params = {}
            if (filter.status) params.status = filter.status
            if (filter.priority) params.priority = filter.priority

            const data = await api.get('/tickets', params)
            setTickets(data.tickets || [])
        } catch (error) {
            console.error('Failed to fetch tickets:', error)
        } finally {
            setLoading(false)
        }
    }

    const fetchStats = async () => {
        try {
            const data = await api.get('/tickets/stats/dashboard')
            setStats(data)
        } catch (error) {
            console.error('Failed to fetch stats:', error)
        }
    }

    const updateTicketStatus = async (ticketId, newStatus) => {
        try {
            await api.patch(`/tickets/${ticketId}`, { status: newStatus })
            fetchTickets()
            fetchStats()
        } catch (error) {
            console.error('Failed to update ticket:', error)
        }
    }

    useEffect(() => {
        fetchTickets()
        fetchStats()
    }, [filter])

    const getStatusColor = (status) => {
        switch (status) {
            case 'open': return 'bg-blue-500/10 text-blue-500 border-blue-500/30'
            case 'in_progress': return 'bg-yellow-500/10 text-yellow-500 border-yellow-500/30'
            case 'resolved': return 'bg-green-500/10 text-green-500 border-green-500/30'
            case 'closed': return 'bg-gray-500/10 text-gray-500 border-gray-500/30'
            default: return 'bg-gray-500/10 text-gray-500'
        }
    }

    const getPriorityColor = (priority) => {
        switch (priority) {
            case 'urgent': return 'destructive'
            case 'high': return 'warning'
            case 'medium': return 'default'
            case 'low': return 'secondary'
            default: return 'default'
        }
    }

    return (
        <div className="min-h-screen bg-background p-6">
            {/* Header */}
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h1 className="text-2xl font-bold text-foreground flex items-center gap-2">
                        <Ticket className="size-6" />
                        Ticket Management
                    </h1>
                    <p className="text-muted-foreground">Manage citizen-raised issues and discrepancy tickets</p>
                </div>
                <Button onClick={() => { fetchTickets(); fetchStats(); }} variant="outline" className="gap-2">
                    <RefreshCw className="size-4" />
                    Refresh
                </Button>
            </div>

            {/* Stats Cards */}
            {stats && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="bg-card rounded-xl border border-border p-4"
                    >
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-lg bg-blue-500/10">
                                <Ticket className="size-5 text-blue-500" />
                            </div>
                            <div>
                                <p className="text-2xl font-bold">{stats.total_tickets}</p>
                                <p className="text-sm text-muted-foreground">Total Tickets</p>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.1 }}
                        className="bg-card rounded-xl border border-border p-4"
                    >
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-lg bg-yellow-500/10">
                                <Clock className="size-5 text-yellow-500" />
                            </div>
                            <div>
                                <p className="text-2xl font-bold">{stats.pending_action}</p>
                                <p className="text-sm text-muted-foreground">Pending Action</p>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                        className="bg-card rounded-xl border border-border p-4"
                    >
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-lg bg-green-500/10">
                                <CheckCircle2 className="size-5 text-green-500" />
                            </div>
                            <div>
                                <p className="text-2xl font-bold">{stats.resolved}</p>
                                <p className="text-sm text-muted-foreground">Resolved</p>
                            </div>
                        </div>
                    </motion.div>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 }}
                        className="bg-card rounded-xl border border-border p-4"
                    >
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-lg bg-red-500/10">
                                <AlertTriangle className="size-5 text-red-500" />
                            </div>
                            <div>
                                <p className="text-2xl font-bold">{stats.urgent_priority + stats.high_priority}</p>
                                <p className="text-sm text-muted-foreground">High Priority</p>
                            </div>
                        </div>
                    </motion.div>
                </div>
            )}

            {/* Filters */}
            <div className="flex gap-4 mb-6">
                <div className="flex items-center gap-2">
                    <Filter className="size-4 text-muted-foreground" />
                    <select
                        value={filter.status}
                        onChange={(e) => setFilter(prev => ({ ...prev, status: e.target.value }))}
                        className="px-3 py-2 rounded-lg border border-border bg-background"
                    >
                        <option value="">All Status</option>
                        <option value="open">Open</option>
                        <option value="in_progress">In Progress</option>
                        <option value="resolved">Resolved</option>
                        <option value="closed">Closed</option>
                    </select>
                </div>
                <select
                    value={filter.priority}
                    onChange={(e) => setFilter(prev => ({ ...prev, priority: e.target.value }))}
                    className="px-3 py-2 rounded-lg border border-border bg-background"
                >
                    <option value="">All Priority</option>
                    <option value="urgent">Urgent</option>
                    <option value="high">High</option>
                    <option value="medium">Medium</option>
                    <option value="low">Low</option>
                </select>
            </div>

            {/* Tickets List */}
            <div className="grid gap-4">
                {loading ? (
                    <div className="text-center py-12 text-muted-foreground">
                        Loading tickets...
                    </div>
                ) : tickets.length === 0 ? (
                    <div className="text-center py-12 text-muted-foreground">
                        No tickets found. Citizens can raise tickets from plot details.
                    </div>
                ) : (
                    tickets.map((ticket, index) => (
                        <motion.div
                            key={ticket.id}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: index * 0.05 }}
                            className="bg-card rounded-xl border border-border p-4 hover:shadow-md transition-shadow"
                        >
                            <div className="flex items-start justify-between">
                                <div className="flex-1">
                                    <div className="flex items-center gap-3 mb-2">
                                        <span className="font-mono text-sm text-muted-foreground">
                                            {ticket.ticket_number}
                                        </span>
                                        <Badge className={cn('border', getStatusColor(ticket.status))}>
                                            {ticket.status.replace('_', ' ')}
                                        </Badge>
                                        <Badge variant={getPriorityColor(ticket.priority)}>
                                            {ticket.priority}
                                        </Badge>
                                    </div>

                                    <h3 className="font-semibold text-foreground mb-1">{ticket.subject}</h3>
                                    <p className="text-sm text-muted-foreground mb-3">{ticket.description}</p>

                                    <div className="flex flex-wrap gap-4 text-sm text-muted-foreground">
                                        <span className="flex items-center gap-1">
                                            <User className="size-4" />
                                            {ticket.citizen_name}
                                        </span>
                                        <span className="flex items-center gap-1">
                                            <Phone className="size-4" />
                                            {ticket.citizen_phone}
                                        </span>
                                        <span className="flex items-center gap-1">
                                            <MapPin className="size-4" />
                                            {ticket.plot_id}
                                        </span>
                                        <span className="flex items-center gap-1">
                                            <MessageSquare className="size-4" />
                                            {ticket.comments_count || 0} comments
                                        </span>
                                        <span className="flex items-center gap-1">
                                            <Clock className="size-4" />
                                            {new Date(ticket.created_at).toLocaleDateString()}
                                        </span>
                                    </div>
                                </div>

                                <div className="flex flex-col gap-2 ml-4">
                                    {ticket.status === 'open' && (
                                        <Button
                                            size="sm"
                                            onClick={() => updateTicketStatus(ticket.id, 'in_progress')}
                                        >
                                            Start Work
                                        </Button>
                                    )}
                                    {ticket.status === 'in_progress' && (
                                        <Button
                                            size="sm"
                                            variant="success"
                                            onClick={() => updateTicketStatus(ticket.id, 'resolved')}
                                        >
                                            Resolve
                                        </Button>
                                    )}
                                    <Button
                                        size="sm"
                                        variant="outline"
                                        className="gap-1"
                                        onClick={() => setSelectedTicket(ticket)}
                                    >
                                        Details <ChevronRight className="size-4" />
                                    </Button>
                                </div>
                            </div>
                        </motion.div>
                    ))
                )}
            </div>

            {/* Ticket Detail Modal */}
            {selectedTicket && (
                <div
                    className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
                    onClick={() => setSelectedTicket(null)}
                >
                    <div
                        className="bg-card rounded-xl border border-border shadow-xl max-w-2xl w-full max-h-[80vh] overflow-y-auto p-6"
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="flex items-start justify-between mb-4">
                            <div>
                                <span className="font-mono text-sm text-muted-foreground">
                                    {selectedTicket.ticket_number}
                                </span>
                                <h2 className="text-xl font-semibold mt-1">{selectedTicket.subject}</h2>
                            </div>
                            <button onClick={() => setSelectedTicket(null)} className="text-muted-foreground hover:text-foreground">✕</button>
                        </div>

                        <div className="space-y-4">
                            <div>
                                <h4 className="text-sm font-medium text-muted-foreground mb-1">Description</h4>
                                <p className="text-foreground">{selectedTicket.description}</p>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <h4 className="text-sm font-medium text-muted-foreground mb-1">Citizen</h4>
                                    <p className="font-medium">{selectedTicket.citizen_name}</p>
                                    <p className="text-sm text-muted-foreground">{selectedTicket.citizen_phone}</p>
                                </div>
                                <div>
                                    <h4 className="text-sm font-medium text-muted-foreground mb-1">Plot</h4>
                                    <p className="font-medium">{selectedTicket.plot_id}</p>
                                    <p className="text-sm text-muted-foreground">{selectedTicket.village_code}</p>
                                </div>
                            </div>

                            <div className="flex gap-2 pt-4">
                                <Button variant="outline" onClick={() => setSelectedTicket(null)} className="flex-1">
                                    Close
                                </Button>
                                {selectedTicket.status !== 'resolved' && (
                                    <Button
                                        className="flex-1"
                                        onClick={() => {
                                            updateTicketStatus(selectedTicket.id, 'resolved')
                                            setSelectedTicket(null)
                                        }}
                                    >
                                        Mark Resolved
                                    </Button>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default TicketManagement
