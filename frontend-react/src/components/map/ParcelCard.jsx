import { useState } from 'react'
import { motion } from 'framer-motion'
import { MapPin, User, Ruler, FileText, AlertTriangle, CheckCircle2, Info, Ticket } from 'lucide-react'
import { Badge, Button } from '@/components/ui'
import { cn, formatArea } from '@/lib/utils'
import RaiseTicketModal from '../tickets/RaiseTicketModal'

export function ParcelCard({ parcel, expanded = false, onViewOnMap }) {
  const [showTicketModal, setShowTicketModal] = useState(false)

  if (!parcel) return null

  const props = parcel.properties || parcel

  // Extract all available properties
  const {
    plot_id,
    village_name,
    village_code,
    owner_name_hindi,
    owner_name_english,
    owner_name_hi,
    owner_name_en,
    computed_area_sqm,
    recorded_area_sqm,
    area_difference_sqm,
    discrepancy_status,
    discrepancy_type,
    discrepancy_severity,
    discrepancy_explanation,
    has_discrepancy,
    severity,
    khata_number,
    khatauni_number,
    khasra_number,
  } = props

  // Use available owner name fields
  const ownerNameHindi = owner_name_hindi || owner_name_hi
  const ownerNameEnglish = owner_name_english || owner_name_en

  // Use available khata/khasra numbers
  const recordNumber = khata_number || khatauni_number || khasra_number

  // Calculate area difference if both values exist
  const computedArea = computed_area_sqm ? parseFloat(computed_area_sqm) : null
  const recordedArea = recorded_area_sqm ? parseFloat(recorded_area_sqm) : null

  let areaDiff = null
  let areaDiffSqm = area_difference_sqm ? parseFloat(area_difference_sqm) : null

  if (computedArea && recordedArea) {
    areaDiff = ((computedArea - recordedArea) / recordedArea * 100).toFixed(1)
    if (!areaDiffSqm) {
      areaDiffSqm = (computedArea - recordedArea).toFixed(2)
    }
  }

  // Determine if there's a discrepancy
  const hasDiscrepancy = has_discrepancy === true ||
    (severity && discrepancy_status !== 'resolved') ||
    (discrepancy_type && discrepancy_status !== 'resolved')

  const effectiveSeverity = discrepancy_severity || severity || 'minor'
  const isMatched = !hasDiscrepancy

  return (
    <>
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className={cn(
          'bg-card rounded-xl border border-border',
          expanded ? 'p-0' : 'p-4 hover:shadow-md transition-shadow cursor-pointer'
        )}
      >
        {/* Header */}
        <div className={cn('flex items-start justify-between', expanded && 'pb-4')}>
          <div className="flex items-center gap-3">
            <div className={cn(
              "flex size-10 items-center justify-center rounded-lg",
              hasDiscrepancy
                ? effectiveSeverity === 'major' ? 'bg-destructive/10 text-destructive' : 'bg-warning/10 text-warning'
                : 'bg-success/10 text-success'
            )}>
              {hasDiscrepancy ? <AlertTriangle className="size-5" /> : <MapPin className="size-5" />}
            </div>
            <div>
              <h3 className="font-semibold text-foreground">{plot_id || 'Unknown Plot'}</h3>
              <p className="text-sm text-muted-foreground">
                {village_name || village_code || 'Unknown Village'}
              </p>
            </div>
          </div>
          <Badge variant={isMatched ? 'success' : effectiveSeverity === 'major' ? 'destructive' : 'warning'}>
            {isMatched ? 'Matched' : effectiveSeverity.charAt(0).toUpperCase() + effectiveSeverity.slice(1)}
          </Badge>
        </div>

        {/* Details - shown when expanded */}
        {expanded && (
          <div className="space-y-4 pt-4 border-t border-border">
            {/* Owner Info */}
            <div className="flex items-start gap-3">
              <User className="size-5 text-muted-foreground shrink-0 mt-0.5" />
              <div>
                <p className="text-sm text-muted-foreground">Owner</p>
                <p className="font-medium text-foreground">
                  {ownerNameHindi || ownerNameEnglish || 'Not specified'}
                </p>
                {ownerNameEnglish && ownerNameHindi && (
                  <p className="text-sm text-muted-foreground">{ownerNameEnglish}</p>
                )}
              </div>
            </div>

            {/* Area Comparison */}
            <div className="flex items-start gap-3">
              <Ruler className="size-5 text-muted-foreground shrink-0 mt-0.5" />
              <div className="flex-1">
                <p className="text-sm text-muted-foreground">Area Comparison</p>
                <div className="grid grid-cols-2 gap-4 mt-2">
                  <div className="p-3 rounded-lg bg-muted/50">
                    <p className="text-xs text-muted-foreground">Map (Computed)</p>
                    <p className="font-medium text-foreground">
                      {computedArea ? formatArea(computedArea) : 'N/A'}
                    </p>
                  </div>
                  <div className="p-3 rounded-lg bg-muted/50">
                    <p className="text-xs text-muted-foreground">Record (Official)</p>
                    <p className="font-medium text-foreground">
                      {recordedArea ? formatArea(recordedArea) : 'N/A'}
                    </p>
                  </div>
                </div>

                {/* Area Difference Display */}
                {areaDiff !== null && (
                  <div className={cn(
                    'mt-2 p-3 rounded-lg text-sm',
                    Math.abs(areaDiff) > 10
                      ? 'bg-destructive/10 text-destructive border border-destructive/30'
                      : Math.abs(areaDiff) > 5
                        ? 'bg-warning/10 text-warning-foreground border border-warning/30'
                        : 'bg-success/10 text-success border border-success/30'
                  )}>
                    {Math.abs(areaDiff) > 0.1 ? (
                      <div className="flex flex-col gap-1">
                        <span className="font-semibold">
                          ⚠ Area Mismatch: {areaDiff > 0 ? '+' : ''}{areaDiff}%
                        </span>
                        <span className="text-xs opacity-80">
                          Difference: {areaDiffSqm > 0 ? '+' : ''}{Number(areaDiffSqm).toLocaleString()} m²
                        </span>
                      </div>
                    ) : (
                      <span className="flex items-center gap-2">
                        <CheckCircle2 className="size-4" /> Areas match
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>

            {/* Discrepancy Details */}
            {hasDiscrepancy && discrepancy_type && (
              <div className="flex items-start gap-3">
                <AlertTriangle className="size-5 text-warning shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm text-muted-foreground">Discrepancy Type</p>
                  <p className="font-medium text-foreground capitalize">
                    {discrepancy_type.replace(/_/g, ' ')}
                  </p>
                  {discrepancy_explanation && (
                    <p className="text-sm text-muted-foreground mt-1">{discrepancy_explanation}</p>
                  )}
                </div>
              </div>
            )}

            {/* Record Info */}
            {recordNumber && (
              <div className="flex items-start gap-3">
                <FileText className="size-5 text-muted-foreground shrink-0 mt-0.5" />
                <div>
                  <p className="text-sm text-muted-foreground">Khata/Khasra Number</p>
                  <p className="font-medium text-foreground">{recordNumber}</p>
                </div>
              </div>
            )}

            {/* Status */}
            <div className="flex items-start gap-3">
              {isMatched ? (
                <CheckCircle2 className="size-5 text-success shrink-0 mt-0.5" />
              ) : (
                <Info className="size-5 text-warning shrink-0 mt-0.5" />
              )}
              <div>
                <p className="text-sm text-muted-foreground">Record Status</p>
                <p className={cn(
                  "font-medium",
                  isMatched ? "text-success" : "text-warning"
                )}>
                  {isMatched
                    ? 'No discrepancies detected'
                    : `Pending Review (${discrepancy_status || 'open'})`}
                </p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex flex-wrap gap-2 pt-2">
              {onViewOnMap && (
                <Button onClick={() => onViewOnMap(parcel)} className="flex-1">
                  View on Map
                </Button>
              )}
              <Button
                variant="outline"
                className="flex-1"
                onClick={() => {
                  const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
                  const encodedPlotId = encodeURIComponent(plot_id)
                  window.open(`${apiUrl}/api/nakal/${encodedPlotId}`, '_blank')
                }}
              >
                📄 Download Nakal
              </Button>
              {hasDiscrepancy && (
                <Button
                  variant="destructive"
                  className="flex-1 gap-2"
                  onClick={() => setShowTicketModal(true)}
                >
                  <Ticket className="size-4" />
                  Raise Ticket
                </Button>
              )}
            </div>
          </div>
        )}
      </motion.div>

      {/* Ticket Modal */}
      <RaiseTicketModal
        isOpen={showTicketModal}
        onClose={() => setShowTicketModal(false)}
        plotData={{
          plot_id,
          village_code,
          discrepancy_id: props.discrepancy_id
        }}
      />
    </>
  )
}
