import { useState, useEffect, useCallback, Component } from 'react'
import { useSearchParams } from 'react-router-dom'
import { X, Cuboid, Map as MapIcon } from 'lucide-react'
import { LandMap, Map3D } from '@/components/map'
import { Button, Select } from '@/components/ui'
import { parcelsService, villagesService } from '@/services/parcels'

// Helper to get centroid of geometry
function getCentroid(geometry) {
  if (!geometry) return null

  if (geometry.type === 'Point') {
    return [geometry.coordinates[1], geometry.coordinates[0]]
  }

  if (geometry.type === 'Polygon') {
    const coords = geometry.coordinates[0]
    let lat = 0, lng = 0
    coords.forEach(c => {
      lng += c[0]
      lat += c[1]
    })
    return [lat / coords.length, lng / coords.length]
  }

  return null
}

// Helper to calculate bounding box from GeoJSON features
function calculateBounds(features) {
  if (!features || features.length === 0) return null

  let minLat = Infinity, maxLat = -Infinity
  let minLon = Infinity, maxLon = -Infinity

  features.forEach(feature => {
    if (!feature.geometry) return

    const coords = feature.geometry.type === 'Polygon'
      ? feature.geometry.coordinates[0]
      : feature.geometry.type === 'MultiPolygon'
        ? feature.geometry.coordinates.flat(2)
        : []

    coords.forEach(c => {
      if (Array.isArray(c) && c.length >= 2) {
        const [lon, lat] = c
        if (lon < minLon) minLon = lon
        if (lon > maxLon) maxLon = lon
        if (lat < minLat) minLat = lat
        if (lat > maxLat) maxLat = lat
      }
    })
  })

  if (minLat === Infinity) return null
  return { minLat, maxLat, minLon, maxLon }
}

/** Catches WebGL/resize errors in 3D map and shows fallback (e.g. switch to 2D). */
class Map3DErrorBoundary extends Component {
  state = { hasError: false }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  componentDidCatch(error, info) {
    console.warn('Map3D error (fallback to 2D):', error?.message || error, info?.componentStack)
  }

  render() {
    if (this.state.hasError && this.props.fallback) {
      return this.props.fallback
    }
    return this.props.children
  }
}

export function MapPage() {
  const [searchParams, setSearchParams] = useSearchParams()

  // State
  const [parcels, setParcels] = useState([])
  const [villages, setVillages] = useState([])
  const [selectedParcel, setSelectedParcel] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Filters
  const [selectedVillage, setSelectedVillage] = useState(searchParams.get('village') || '')

  // View mode: '2d' or '3d' (default 2D to avoid WebGL issues until user opts in)
  const [viewMode, setViewMode] = useState('2d')

  // Fly-to state
  const [flyToCenter, setFlyToCenter] = useState(null)
  const [flyToZoom, setFlyToZoom] = useState(null)

  // Fetch villages
  useEffect(() => {
    const fetchVillages = async () => {
      try {
        const data = await villagesService.getAll()
        setVillages(data.villages || [])
      } catch (err) {
        console.error('Failed to fetch villages:', err)
      }
    }
    fetchVillages()
  }, [])

  // Fetch parcels and zoom to village center when village changes
  useEffect(() => {
    const fetchParcels = async () => {
      setLoading(true)
      setError(null)

      try {
        const params = {}
        if (selectedVillage) params.village_code = selectedVillage

        const data = await parcelsService.getGeoJSON(params)
        setParcels(data)

        // If a village is selected, calculate center from parcels and zoom
        if (selectedVillage && data?.features?.length > 0) {
          const bounds = calculateBounds(data.features)
          if (bounds) {
            const centerLat = (bounds.minLat + bounds.maxLat) / 2
            const centerLon = (bounds.minLon + bounds.maxLon) / 2
            setFlyToCenter([centerLat, centerLon])
            setFlyToZoom(15) // Village-level zoom
          }
        }
      } catch (err) {
        console.error('Failed to fetch parcels:', err)
        setError('Failed to load parcels. Please try again.')
        setParcels({
          type: 'FeatureCollection',
          features: [],
        })
      } finally {
        setLoading(false)
      }
    }

    fetchParcels()
  }, [selectedVillage])

  // Handle parcel selection
  const handleParcelSelect = useCallback((parcel) => {
    setSelectedParcel(parcel)

    // Update URL
    if (parcel?.properties?.plot_id) {
      setSearchParams({ plot: parcel.properties.plot_id })
    }
  }, [setSearchParams])

  // Handle parcel close
  const handleParcelClose = useCallback(() => {
    setSelectedParcel(null)
    setSearchParams({})
  }, [setSearchParams])

  // Handle village filter - zoom to village when selected
  const handleVillageChange = useCallback((e) => {
    const village = e.target.value
    setSelectedVillage(village)
    setSearchParams(village ? { village } : {})
  }, [setSearchParams])

  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col">
      {/* Minimal Controls Bar */}
      <div className="absolute top-20 right-4 z-[1000] flex gap-2">
        {/* Village Filter - triggers zoom when selected */}
        <Select
          id="village-filter"
          value={selectedVillage}
          onChange={handleVillageChange}
          options={[
            { value: '', label: 'All Villages' },
            ...villages.map(v => ({ value: v.code, label: v.name })),
          ]}
          className="w-40 bg-card shadow-lg"
        />

        {/* 2D/3D Toggle */}
        <Button
          variant={viewMode === '3d' ? 'default' : 'outline'}
          size="sm"
          onClick={() => setViewMode(viewMode === '2d' ? '3d' : '2d')}
          className="gap-2 shadow-lg"
        >
          {viewMode === '3d' ? (
            <><Cuboid className="size-4" />3D</>
          ) : (
            <><MapIcon className="size-4" />2D</>
          )}
        </Button>
      </div>

      {/* Error Message */}
      {error && (
        <div className="absolute top-20 left-1/2 -translate-x-1/2 z-[1001] bg-destructive-light text-destructive px-4 py-2 text-sm rounded-lg shadow-lg flex items-center gap-2">
          <span>{error}</span>
          <Button variant="ghost" size="icon-sm" onClick={() => setError(null)}>
            <X className="size-4" />
          </Button>
        </div>
      )}

      {/* Map */}
      <div className="flex-1 relative">
        {viewMode === '3d' ? (
          <Map3DErrorBoundary
            fallback={
              <div className="w-full h-full flex flex-col items-center justify-center gap-3 bg-muted/30 p-4 text-center">
                <p className="text-sm text-muted-foreground">3D map could not load (WebGL issue).</p>
                <Button onClick={() => setViewMode('2d')} variant="secondary">
                  Switch to 2D map
                </Button>
              </div>
            }
          >
            <Map3D className="w-full h-full" />
          </Map3DErrorBoundary>
        ) : (
          <LandMap
            parcels={parcels}
            selectedParcel={selectedParcel}
            onParcelSelect={handleParcelSelect}
            onParcelClose={handleParcelClose}
            flyToCenter={flyToCenter}
            flyToZoom={flyToZoom}
            loading={loading}
          />
        )}
      </div>
    </div>
  )
}
