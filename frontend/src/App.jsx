import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { useZxing } from 'react-zxing'

function App() {
  const [barcode, setBarcode] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [isScanning, setIsScanning] = useState(false)
  
  // New state to track which user profile is active!
  const [selectedUser, setSelectedUser] = useState('tania')

  const fetchProductData = async (codeToScan) => {
    setLoading(true)
    setError('')
    setResult(null)

    try {
      // We attach the selected user to the URL!
      const response = await fetch(`http://127.0.0.1:8001/scan/${codeToScan}?user=${selectedUser}`)
      
      if (!response.ok) {
        throw new Error('Product not found in database. Try another!')
      }
      
      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleManualSubmit = (e) => {
    e.preventDefault()
    fetchProductData(barcode)
  }

  const { ref } = useZxing({
    paused: !isScanning,
    onDecodeResult(result) {
      const scannedCode = result.getText()
      setBarcode(scannedCode)
      setIsScanning(false)
      fetchProductData(scannedCode)
    },
    onError(err) {
      // Ignore routine scanning errors
    }
  })

  return (
    <div style={{ fontFamily: 'system-ui, sans-serif', maxWidth: '600px', margin: '0 auto', padding: '20px', color: '#fff' }}>
      <h1>🥑 Permissive Health</h1>
      
      {/* The New Profile Selector */}
      <div style={{ backgroundColor: '#2c3e50', padding: '15px', borderRadius: '8px', marginBottom: '20px' }}>
        <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>Who is scanning?</label>
        <select 
          value={selectedUser} 
          onChange={(e) => setSelectedUser(e.target.value)}
          style={{ width: '100%', padding: '10px', fontSize: '16px', borderRadius: '4px', border: 'none' }}
        >
          <option value="tania">Tania (Lactose Intolerant, Student)</option>
          <option value="samay">samay (High BP, Corporate Job)</option>
          <option value="aisha">Aisha (Gym-goer, Muscle Gain)</option>
        </select>
      </div>

      {isScanning ? (
        <div style={{ backgroundColor: '#fff', padding: '10px', borderRadius: '8px', marginBottom: '20px' }}>
          <video ref={ref} style={{ width: '100%', borderRadius: '4px' }} />
          <button 
            onClick={() => setIsScanning(false)} 
            style={{ width: '100%', padding: '10px', marginTop: '10px', backgroundColor: '#ff6b6b', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
            Cancel Scan
          </button>
        </div>
      ) : (
        <form onSubmit={handleManualSubmit} style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
          <input 
            type="text" 
            value={barcode} 
            onChange={(e) => setBarcode(e.target.value)}
            placeholder="Enter barcode..."
            style={{ flex: 1, padding: '12px', fontSize: '16px', color: '#333', borderRadius: '4px', border: '1px solid #ccc' }}
          />
          <button type="submit" disabled={loading} style={{ padding: '12px 20px', fontSize: '16px', backgroundColor: '#4CAF50', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
            {loading ? '...' : 'Search'}
          </button>
          <button 
            type="button" 
            onClick={() => setIsScanning(true)} 
            style={{ padding: '12px 20px', fontSize: '16px', backgroundColor: '#2196F3', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>
            📷 Scan
          </button>
        </form>
      )}

      {error && <p style={{ color: '#ff6b6b', backgroundColor: 'rgba(255,0,0,0.1)', padding: '10px', borderRadius: '4px' }}>{error}</p>}

      {result && (
        <div style={{ backgroundColor: '#f9f9f9', color: '#222', padding: '20px', borderRadius: '8px', border: '1px solid #ddd' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2 style={{ marginTop: 0 }}>{result.product_name}</h2>
            <span style={{ backgroundColor: '#4CAF50', color: 'white', padding: '4px 8px', borderRadius: '12px', fontSize: '12px', fontWeight: 'bold' }}>
              For {result.active_user}
            </span>
          </div>
          <p style={{ margin: '5px 0' }}><strong>Brand:</strong> {result.brand}</p>
          <hr style={{ borderColor: '#ddd', margin: '15px 0' }} />
          <h3 style={{ color: '#2c3e50', display: 'flex', alignItems: 'center', gap: '8px' }}>
            🤖 Negotiator Advice:
          </h3>
          <div style={{ fontSize: '15px', lineHeight: '1.6', color: '#333' }}>
            <ReactMarkdown>{result.ai_negotiator_advice}</ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  )
}

export default App