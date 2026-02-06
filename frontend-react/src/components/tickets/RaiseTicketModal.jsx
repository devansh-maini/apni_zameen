import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, Send, AlertTriangle, CheckCircle } from 'lucide-react'
import { Button } from '../ui/Button'
import { cn } from '../../lib/utils'
import { api } from '../../services/api'

/**
 * Modal for citizens to raise a ticket about a discrepancy
 */
export function RaiseTicketModal({ isOpen, onClose, plotData }) {
    const [formData, setFormData] = useState({
        citizen_name: '',
        citizen_phone: '',
        citizen_email: '',
        citizen_address: '',
        subject: '',
        description: '',
        priority: 'medium'
    })
    const [isSubmitting, setIsSubmitting] = useState(false)
    const [submitResult, setSubmitResult] = useState(null)

    const handleChange = (e) => {
        const { name, value } = e.target
        setFormData(prev => ({ ...prev, [name]: value }))
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        setIsSubmitting(true)
        setSubmitResult(null)

        try {
            const result = await api.post('/tickets', {
                ...formData,
                plot_id: plotData?.plot_id,
                village_code: plotData?.village_code,
                discrepancy_id: plotData?.discrepancy_id
            })

            // api.post returns data directly on success, throws on error
            setSubmitResult({
                success: true,
                message: `Ticket created successfully! Your ticket number is: ${result.ticket_number}`
            })
            // Reset form after successful submission
            setFormData({
                citizen_name: '',
                citizen_phone: '',
                citizen_email: '',
                citizen_address: '',
                subject: '',
                description: '',
                priority: 'medium'
            })
        } catch (error) {
            setSubmitResult({
                success: false,
                message: error.message || 'Failed to create ticket. Please try again.'
            })
        } finally {
            setIsSubmitting(false)
        }
    }

    if (!isOpen) return null

    return (
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
                onClick={onClose}
            >
                <motion.div
                    initial={{ scale: 0.95, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    exit={{ scale: 0.95, opacity: 0 }}
                    className="bg-card rounded-xl border border-border shadow-xl max-w-lg w-full max-h-[90vh] overflow-y-auto"
                    onClick={(e) => e.stopPropagation()}
                >
                    {/* Header */}
                    <div className="flex items-center justify-between p-4 border-b border-border">
                        <div>
                            <h2 className="text-lg font-semibold text-foreground">🎫 Raise a Ticket</h2>
                            <p className="text-sm text-muted-foreground">
                                Report an issue for plot: {plotData?.plot_id}
                            </p>
                        </div>
                        <button
                            onClick={onClose}
                            className="p-2 rounded-lg hover:bg-muted transition-colors"
                        >
                            <X className="size-5" />
                        </button>
                    </div>

                    {/* Form */}
                    <form onSubmit={handleSubmit} className="p-4 space-y-4">
                        {/* Success/Error Message */}
                        {submitResult && (
                            <div className={cn(
                                'p-4 rounded-lg flex items-start gap-3',
                                submitResult.success
                                    ? 'bg-success/10 text-success border border-success/30'
                                    : 'bg-destructive/10 text-destructive border border-destructive/30'
                            )}>
                                {submitResult.success ? (
                                    <CheckCircle className="size-5 shrink-0 mt-0.5" />
                                ) : (
                                    <AlertTriangle className="size-5 shrink-0 mt-0.5" />
                                )}
                                <p className="text-sm">{submitResult.message}</p>
                            </div>
                        )}

                        {/* Personal Details */}
                        <div className="space-y-3">
                            <h3 className="text-sm font-medium text-muted-foreground">Your Details</h3>

                            <div className="grid grid-cols-2 gap-3">
                                <div>
                                    <label className="block text-sm font-medium mb-1">Name *</label>
                                    <input
                                        type="text"
                                        name="citizen_name"
                                        value={formData.citizen_name}
                                        onChange={handleChange}
                                        required
                                        placeholder="आपका नाम"
                                        className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-1">Phone *</label>
                                    <input
                                        type="tel"
                                        name="citizen_phone"
                                        value={formData.citizen_phone}
                                        onChange={handleChange}
                                        required
                                        placeholder="9876543210"
                                        pattern="[0-9]{10}"
                                        className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary"
                                    />
                                </div>
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-1">Email (Optional)</label>
                                <input
                                    type="email"
                                    name="citizen_email"
                                    value={formData.citizen_email}
                                    onChange={handleChange}
                                    placeholder="email@example.com"
                                    className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-1">Address (Optional)</label>
                                <input
                                    type="text"
                                    name="citizen_address"
                                    value={formData.citizen_address}
                                    onChange={handleChange}
                                    placeholder="गाँव/मोहल्ला, तहसील"
                                    className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary"
                                />
                            </div>
                        </div>

                        {/* Issue Details */}
                        <div className="space-y-3 pt-2 border-t border-border">
                            <h3 className="text-sm font-medium text-muted-foreground">Issue Details</h3>

                            <div>
                                <label className="block text-sm font-medium mb-1">Subject *</label>
                                <input
                                    type="text"
                                    name="subject"
                                    value={formData.subject}
                                    onChange={handleChange}
                                    required
                                    placeholder="Brief description of your issue"
                                    className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-1">Description *</label>
                                <textarea
                                    name="description"
                                    value={formData.description}
                                    onChange={handleChange}
                                    required
                                    rows={4}
                                    placeholder="Please describe the issue in detail. Include any relevant information about the discrepancy, ownership, or documentation."
                                    className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary resize-none"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-1">Priority</label>
                                <select
                                    name="priority"
                                    value={formData.priority}
                                    onChange={handleChange}
                                    className="w-full px-3 py-2 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary/20 focus:border-primary"
                                >
                                    <option value="low">Low - General inquiry</option>
                                    <option value="medium">Medium - Needs attention</option>
                                    <option value="high">High - Urgent issue</option>
                                    <option value="urgent">Urgent - Immediate action required</option>
                                </select>
                            </div>
                        </div>

                        {/* Submit Button */}
                        <div className="flex gap-3 pt-4">
                            <Button
                                type="button"
                                variant="outline"
                                onClick={onClose}
                                className="flex-1"
                            >
                                Cancel
                            </Button>
                            <Button
                                type="submit"
                                disabled={isSubmitting}
                                className="flex-1 gap-2"
                            >
                                {isSubmitting ? (
                                    <>
                                        <span className="animate-spin">⏳</span>
                                        Submitting...
                                    </>
                                ) : (
                                    <>
                                        <Send className="size-4" />
                                        Submit Ticket
                                    </>
                                )}
                            </Button>
                        </div>

                        <p className="text-xs text-muted-foreground text-center">
                            Officials will be notified and will respond to your ticket soon.
                            You can track your ticket status using your phone number.
                        </p>
                    </form>
                </motion.div>
            </motion.div>
        </AnimatePresence>
    )
}

export default RaiseTicketModal
