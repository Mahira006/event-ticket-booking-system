import { useEffect, useMemo, useRef, useState } from 'react'
import { Ticket, Search, CalendarDays, MapPin, LogOut, ShieldCheck, X, Armchair, Menu } from 'lucide-react'
import { api } from './api'

const EVENT_CATEGORIES = ['concert', 'conference', 'sports', 'theatre']
const money = value => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(value)
const prettyDate = value => new Date(value).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })
const localDateTimeValue = value => {
  const date = new Date(value)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || '')
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user') || 'null'))
  const [page, setPage] = useState('events')
  const [events, setEvents] = useState([])
  const [managedEvents, setManagedEvents] = useState([])
  const [categories, setCategories] = useState(EVENT_CATEGORIES)
  const [bookings, setBookings] = useState([])
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('')
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [authMode, setAuthMode] = useState('login')
  const [authForm, setAuthForm] = useState({ name: '', email: '', password: '' })
  const [bookingQty, setBookingQty] = useState({})
  const [bookingConfirm, setBookingConfirm] = useState(null)
  const [bookingSubmitting, setBookingSubmitting] = useState(false)
  const [bookingTab, setBookingTab] = useState('all')
  const [showCreate, setShowCreate] = useState(false)
  const [eventForm, setEventForm] = useState({
    event_code: '', name: '', venue: '', category: '',
    event_datetime: '', ticket_price: 499, available_seats: 100
  })
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [eventsLoading, setEventsLoading] = useState(true)
  const [bookingsLoading, setBookingsLoading] = useState(false)
  const [managedLoading, setManagedLoading] = useState(false)
  const [authSubmitting, setAuthSubmitting] = useState(false)
  const [bookingError, setBookingError] = useState('')
  const eventsRequest = useRef(0)

  const flash = (message, isError = false) => {
    setNotice(isError ? '' : message)
    setError(isError ? message : '')
    window.setTimeout(() => { setNotice(''); setError('') }, 4000)
  }

  async function loadEvents() {
    const requestId = ++eventsRequest.current
    setEventsLoading(true)
    try {
      const params = new URLSearchParams()
      if (query) params.set('q', query)
      if (category) params.set('category', category)
      if (dateFrom) params.set('date_from', new Date(`${dateFrom}T00:00:00`).toISOString())
      if (dateTo) params.set('date_to', new Date(`${dateTo}T23:59:59.999`).toISOString())
      if (minPrice !== '') params.set('min_price', minPrice)
      if (maxPrice !== '') params.set('max_price', maxPrice)
      const path = params.toString() ? `/api/events/search?${params}` : '/api/events'
      const nextEvents = await api(path)
      if (requestId === eventsRequest.current) setEvents(nextEvents)
    } catch (e) {
      if (requestId === eventsRequest.current) flash(e.message, true)
    } finally {
      if (requestId === eventsRequest.current) setEventsLoading(false)
    }
  }

  async function loadBookings() {
    if (!token) return
    setBookingsLoading(true)
    try { setBookings(await api(user?.role === 'admin' ? '/api/bookings/admin' : '/api/bookings/me', { token })) }
    catch (e) { handleApiError(e) }
    finally { setBookingsLoading(false) }
  }

  async function loadManagedEvents() {
    if (!token || user?.role !== 'admin') return
    setManagedLoading(true)
    try { setManagedEvents(await api('/api/events/mine', { token })) }
    catch (e) { handleApiError(e) }
    finally { setManagedLoading(false) }
  }

  const handleApiError = e => {
    if (e.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      setToken('')
      setUser(null)
      setManagedEvents([])
      setBookings([])
      setAuthForm({ name: '', email: '', password: '' })
      setBookingConfirm(null)
      setShowCreate(false)
      setPage('login')
      flash('Your session has expired. Please sign in again.', true)
      return
    }
    flash(e.message, true)
  }

  useEffect(() => {
    const timeout = window.setTimeout(loadEvents, 300)
    return () => window.clearTimeout(timeout)
  }, [query, category, dateFrom, dateTo, minPrice, maxPrice])
  useEffect(() => {
    api('/api/events/categories').then(setCategories).catch(e => flash(e.message, true))
  }, [])
  useEffect(() => { if (token) loadBookings() }, [token, user?.role])
  useEffect(() => { if (page === 'manage') loadManagedEvents() }, [token, page])

  function saveSession(data) {
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(data.user))
    setToken(data.access_token)
    setUser(data.user)
    setPage('events')
  }

  async function submitAuth(e) {
    e.preventDefault()
    setAuthSubmitting(true)
    try {
      if (authMode === 'register') {
        await api('/api/auth/register', { method: 'POST', body: JSON.stringify(authForm) })
        flash('Account created. Please log in.')
        setAuthMode('login')
        setAuthForm({ name: '', email: authForm.email, password: '' })
      } else {
        const data = await api('/api/auth/login', { method: 'POST', body: JSON.stringify({ email: authForm.email, password: authForm.password }) })
        saveSession(data)
        setAuthForm({ name: '', email: '', password: '' })
        flash('Welcome back!')
      }
    } catch (e) { flash(e.message, true) }
    finally { setAuthSubmitting(false) }
  }

  function logout() {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setToken('')
    setUser(null)
    setManagedEvents([])
    setBookings([])
    setPage('events')
    setAuthForm({ name: '', email: '', password: '' })
    setMobileMenuOpen(false)
    setBookingConfirm(null)
    setShowCreate(false)
    flash('You have been logged out.')
  }

  function startBooking(event) {
    if (user?.role === 'admin') return
    if (!token) { setPage('login'); flash('Please log in to book tickets.', true); return }
    const tickets = Number(bookingQty[event.id] || 1)
    if (!Number.isInteger(tickets) || tickets < 1 || tickets > event.available_seats) {
      flash('Enter a valid ticket quantity within the available seats.', true)
      return
    }
    setBookingError('')
    setBookingConfirm({ event, tickets, requestKey: crypto.randomUUID() })
  }

  async function confirmBooking() {
    if (!bookingConfirm || bookingSubmitting) return
    const { event, tickets, requestKey } = bookingConfirm
    setBookingSubmitting(true)
    setBookingError('')
    try {
      await api(`/api/events/${event.id}/book`, {
        method: 'POST',
        token,
        headers: { 'Idempotency-Key': requestKey },
        body: JSON.stringify({ tickets })
      })
      setBookingConfirm(null)
      flash('Booking Successful!')
      await loadEvents()
      await loadBookings()
    } catch (e) {
      if (e.status === 401) handleApiError(e)
      else setBookingError(e.message)
    }
    finally { setBookingSubmitting(false) }
  }

  async function cancelBooking(id) {
    try {
      await api(`/api/bookings/${id}/cancel`, { method: 'POST', token })
      flash('Booking cancelled and seats returned.')
      await loadBookings()
      await loadEvents()
    } catch (e) { handleApiError(e) }
  }

  async function createEvent(e) {
    e.preventDefault()
    if (eventForm.name.trim().length < 2 || eventForm.venue.trim().length < 2) {
      flash("Name and venue must contain at least 2 characters.", true)
      return
    }
    try {
      const payload = { ...eventForm, name: eventForm.name.trim(), venue: eventForm.venue.trim(), event_datetime: new Date(eventForm.event_datetime).toISOString(), ticket_price: Number(eventForm.ticket_price), available_seats: Number(eventForm.available_seats) }
      if (editingId) delete payload.available_seats
      await api(editingId ? `/api/events/${editingId}` : '/api/events', { method: editingId ? 'PUT' : 'POST', token, body: JSON.stringify(payload) })
      setShowCreate(false)
      setEditingId(null)
      setEventForm({ event_code: '', name: '', venue: '', category: '', event_datetime: '', ticket_price: 499, available_seats: 100 })
      flash(editingId ? 'Event updated successfully.' : 'Event created successfully.')
      await Promise.all([loadEvents(), loadManagedEvents()])
    } catch (e) { handleApiError(e) }
  }

  function startEdit(event) {
    setEditingId(event.id)
    setEventForm({
      event_code: event.event_code, name: event.name, venue: event.venue,
      category: event.category, event_datetime: localDateTimeValue(event.event_datetime),
      ticket_price: event.ticket_price, available_seats: event.available_seats
    })
    setShowCreate(true)
  }

  async function addSeats(event) {
    const seats = Number(window.prompt('How many additional seats should be added?'))
    if (!Number.isInteger(seats) || seats < 1) return
    try {
      await api(`/api/events/${event.id}/add-seats`, { method: 'POST', token, body: JSON.stringify({ seats }) })
      flash('Additional seats added.')
      await Promise.all([loadEvents(), loadManagedEvents()])
    } catch (e) { handleApiError(e) }
  }

  async function deleteEvent(event) {
    if (!window.confirm(`Delete "${event.name}"? Events with booking history cannot be deleted.`)) return
    try {
      await api(`/api/events/${event.id}`, { method: 'DELETE', token })
      flash('Event deleted.')
      await Promise.all([loadEvents(), loadManagedEvents()])
    } catch (e) { handleApiError(e) }
  }

  const upcoming = useMemo(() => events.filter(event => new Date(event.event_datetime) > new Date()), [events])
  const visibleBookings = bookings.filter(booking => bookingTab === 'all' || booking.status === bookingTab)

  return (
    <div className="min-h-screen bg-[#f6f5f2] text-ink">
      <header className="sticky top-0 z-30 border-b border-black/5 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
          <button onClick={() => setPage('events')} className="flex items-center gap-2 text-xl font-black tracking-tight">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-accent text-white"><Ticket size={19}/></span>
            evently<span className="text-accent">.</span>
          </button>
          <nav className="hidden items-center gap-7 text-sm font-semibold text-slate-600 md:flex">
            <button onClick={() => setPage('events')} className={page === 'events' ? 'text-accent' : ''}>Explore events</button>
            {token && user?.role !== 'admin' && <button onClick={() => { setPage('bookings'); loadBookings() }} className={page === 'bookings' ? 'text-accent' : ''}>My bookings</button>}
            {user?.role === 'admin' && <>
              <button onClick={() => { setPage('manage'); loadManagedEvents() }} className={page === 'manage' ? 'text-accent' : ''}>Manage events</button>
              <button onClick={() => { setPage('bookings'); loadBookings() }} className={page === 'bookings' ? 'text-accent' : ''}>Bookings</button>
            </>}
          </nav>
          <button type="button" aria-label="Toggle navigation" aria-expanded={mobileMenuOpen} onClick={() => setMobileMenuOpen(open => !open)} className="ml-auto mr-2 grid h-10 w-10 place-items-center rounded-lg border border-slate-200 md:hidden"><Menu size={20}/></button>
          <div className="flex items-center gap-3">
            {user ? <>
              <span className="hidden text-sm font-semibold text-slate-600 sm:inline">{user.name} {user.role === 'admin' && <ShieldCheck className="inline text-accent" size={15}/>}</span>
              <button onClick={logout} className="btn-secondary !px-3"><LogOut size={16}/><span className="hidden sm:inline">Logout</span></button>
            </> : <button onClick={() => setPage('login')} className="btn-primary">Sign in</button>}
          </div>
        </div>
      </header>

      {mobileMenuOpen && <nav className="border-b border-black/5 bg-white px-5 py-4 md:hidden" aria-label="Mobile navigation">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 text-sm font-semibold">
          <button onClick={() => { setPage('events'); setMobileMenuOpen(false) }}>Explore events</button>
          {token && user?.role !== 'admin' && <button onClick={() => { setPage('bookings'); setMobileMenuOpen(false); loadBookings() }}>My bookings</button>}
          {user?.role === 'admin' && <>
            <button onClick={() => { setPage('manage'); setMobileMenuOpen(false); loadManagedEvents() }}>Manage events</button>
            <button onClick={() => { setPage('bookings'); setMobileMenuOpen(false); loadBookings() }}>Bookings</button>
          </>}
        </div>
      </nav>}

      {(notice || error) && <div className={`mx-auto mt-4 max-w-7xl rounded-xl px-4 py-3 text-sm ${error ? 'bg-red-50 text-red-700' : 'bg-emerald-50 text-emerald-700'}`}>{error || notice}</div>}

      <main className="mx-auto max-w-7xl px-5 pb-20 pt-8">
        {page === 'login' || page === 'register' ? (
          <div className="mx-auto grid max-w-4xl overflow-hidden rounded-3xl bg-white shadow-soft md:grid-cols-2">
            <div className="hidden min-h-[520px] flex-col justify-between bg-ink p-10 text-white md:flex">
              <div className="text-sm font-bold tracking-widest text-violet-300">EVENTLY / YOUR CITY, YOUR MOMENTS</div>
              <div><p className="mb-4 text-4xl font-black leading-tight">Make room for<br/>memories.</p><p className="max-w-xs text-sm leading-6 text-slate-300">Discover experiences, reserve your place and spend less time waiting.</p></div>
              <p className="text-xs text-slate-400">Find something worth looking forward to.</p>
            </div>
            <form onSubmit={submitAuth} className="p-8 sm:p-12">
              <p className="text-sm font-bold uppercase tracking-widest text-accent">{authMode === 'login' ? 'Welcome back' : 'Get started'}</p>
              <h1 className="mt-3 text-3xl font-black">{authMode === 'login' ? 'Sign in to Evently' : 'Create your account'}</h1>
              <p className="mt-2 text-sm text-slate-500">Sign in to explore events or manage your account.</p>
              {authMode === 'register' && <label className="field-label">Full name<input className="field" required minLength="2" value={authForm.name} onChange={e => setAuthForm({...authForm, name:e.target.value})}/></label>}
              <label className="field-label">Email address<input className="field" type="email" required value={authForm.email} onChange={e => setAuthForm({...authForm, email:e.target.value})}/></label>
              <label className="field-label">Password<input className="field" type="password" minLength="8" required value={authForm.password} onChange={e => setAuthForm({...authForm, password:e.target.value})}/></label>
              <button disabled={authSubmitting} className="btn-primary mt-7 w-full justify-center py-3 disabled:opacity-50">{authSubmitting ? 'Please wait…' : (authMode === 'login' ? 'Sign in' : 'Create account')}</button>
              <p className="mt-6 text-center text-sm text-slate-500">{authMode === 'login' ? "Don't have an account?" : 'Already registered?'} <button type="button" className="font-bold text-accent" onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}>{authMode === 'login' ? 'Create one' : 'Sign in'}</button></p>
            </form>
          </div>
        ) : page === 'bookings' ? (
          <section>
            <div className="mb-8"><p className="eyebrow">{user?.role === 'admin' ? 'ADMIN WORKSPACE' : 'YOUR ACCOUNT'}</p><h1 className="page-title">{user?.role === 'admin' ? 'Event bookings' : 'My bookings'}</h1><p className="mt-2 text-slate-500">{user?.role === 'admin' ? 'Customer bookings for events you manage.' : 'Your upcoming plans and booking history, all in one place.'}</p></div>
            <div className="mb-6 flex flex-wrap gap-2" role="tablist" aria-label="Booking status">
              {[['all', 'All Bookings'], ['confirmed', 'Confirmed Bookings'], ['cancelled', 'Cancelled Bookings']].map(([value, label]) =>
                <button key={value} role="tab" aria-selected={bookingTab === value} onClick={() => setBookingTab(value)} className={bookingTab === value ? 'btn-primary' : 'btn-secondary'}>{label}</button>
              )}
            </div>
            {bookingsLoading ? <LoadingState text="Loading bookings…"/> : visibleBookings.length === 0 ? <EmptyState title={bookings.length === 0 ? 'No bookings yet' : `No ${bookingTab} bookings`} text={user?.role === 'admin' ? 'Bookings for your events will appear here.' : 'Explore events and reserve your first experience.'}/> :
              <div className="grid gap-4">{visibleBookings.map(booking => <div key={booking.id} className="flex flex-col justify-between gap-5 rounded-2xl bg-white p-6 shadow-card sm:flex-row sm:items-center">
                <div>
                  <div className="mb-2 flex items-center gap-2"><span className={`status ${booking.status}`}>{booking.status}</span><span className="text-xs text-slate-400">Booking #{booking.id}</span></div>
                  <h3 className="text-xl font-bold">{booking.event.name}</h3>
                  {user?.role === 'admin' && <p className="mt-2 text-sm text-slate-600">{booking.customer.name} · {booking.customer.email}</p>}
                  <p className="mt-2 text-sm text-slate-500">{prettyDate(booking.event.event_datetime)} · {booking.event.venue}</p>
                  <p className="mt-2 text-sm text-slate-600">{booking.tickets} ticket(s) · {money(booking.total_price)}</p>
                  <p className="mt-1 text-xs text-slate-400">Booked {prettyDate(booking.booked_at)}</p>
                </div>
                {user?.role !== 'admin' && booking.status === 'confirmed' && new Date(booking.event.event_datetime) > new Date() && <button onClick={() => cancelBooking(booking.id)} className="btn-danger">Cancel booking</button>}
              </div>)}</div>}
          </section>
        ) : page === 'manage' && user?.role === 'admin' ? (
          <section>
            <div className="mb-8 flex flex-wrap items-end justify-between gap-4"><div><p className="eyebrow">ADMIN WORKSPACE</p><h1 className="page-title">Manage your events</h1><p className="mt-2 text-slate-500">Only events created by your admin account are listed here.</p></div><button onClick={() => { setEditingId(null); setEventForm({ event_code: '', name: '', venue: '', category: '', event_datetime: '', ticket_price: 499, available_seats: 100 }); setShowCreate(true) }} className="btn-primary">Create event</button></div>
            {managedLoading ? <LoadingState text="Loading events…"/> : managedEvents.length === 0 ? <EmptyState title="No events yet" text="Create an event to start managing your listings."/> :
              <div className="grid gap-4">{managedEvents.map(event => <article key={event.id} className="flex flex-col justify-between gap-5 rounded-2xl bg-white p-6 shadow-card sm:flex-row sm:items-center">
                <div><p className="text-xs font-semibold uppercase tracking-widest text-accent">{event.event_code} · {event.category}</p><h2 className="mt-2 text-xl font-bold">{event.name}</h2><p className="mt-2 text-sm text-slate-500">{prettyDate(event.event_datetime)} · {event.venue}</p><p className="mt-2 text-sm text-slate-600">{event.available_seats} seats available · {money(event.ticket_price)} per ticket</p></div>
                <div className="flex flex-wrap gap-2"><button onClick={() => startEdit(event)} className="btn-secondary">Edit</button><button onClick={() => addSeats(event)} className="btn-secondary">Add seats</button><button onClick={() => deleteEvent(event)} className="btn-danger">Delete</button></div>
              </article>)}</div>}
          </section>
        ) : (
          <>
            <section className="relative overflow-hidden rounded-[2rem] bg-ink px-7 py-12 text-white sm:px-12 sm:py-16">
              <div className="hero-orb orb-one"></div><div className="hero-orb orb-two"></div>
              <div className="relative z-10 max-w-2xl">
                <p className="mb-4 text-xs font-bold uppercase tracking-[.25em] text-violet-300">DISCOVER · EXPERIENCE · REPEAT</p>
                <h1 className="text-4xl font-black leading-tight sm:text-6xl">Your next great<br/><span className="text-violet-300">story starts here.</span></h1>
                <p className="mt-5 max-w-lg text-sm leading-7 text-slate-300 sm:text-base">From live music to big ideas, find the moments that bring people together.</p>
                <button onClick={() => document.getElementById('event-list')?.scrollIntoView({behavior:'smooth'})} className="btn-light mt-8">Explore events <span>↘</span></button>
              </div>
              <div className="absolute bottom-8 right-10 hidden rotate-6 rounded-2xl border border-white/20 bg-white/10 p-5 backdrop-blur sm:block"><Ticket size={68} strokeWidth={1}/><p className="mt-3 text-xs font-bold tracking-widest">MAKE IT A MOMENT</p></div>
            </section>
            <section id="event-list" className="pt-14">
              <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
                <div><p className="eyebrow">CURATED FOR YOU</p><h2 className="page-title">Explore events</h2><p className="mt-2 text-sm text-slate-500">{upcoming.length} upcoming experiences to discover</p></div>
                <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
                  <div className="relative"><Search className="absolute left-3 top-3 text-slate-400" size={17}/><input className="field !mt-0 !w-full !pl-10" placeholder="Search event or venue" value={query} onChange={e=>setQuery(e.target.value)}/></div>
                  <select aria-label="Category" className="field !mt-0 !w-full" value={category} onChange={e=>setCategory(e.target.value)}><option value="">All categories</option>{categories.map(c=><option key={c} value={c}>{c}</option>)}</select>
                  <label className="field-label !mt-0">Start Date<input aria-label="Start Date" type="date" className="field" value={dateFrom} onChange={e=>setDateFrom(e.target.value)}/></label>
                  <label className="field-label !mt-0">End Date<input aria-label="End Date" type="date" className="field" value={dateTo} onChange={e=>setDateTo(e.target.value)}/></label>
                  <input aria-label="Minimum price" type="number" min="0" placeholder="Min price ₹" className="field !mt-0" value={minPrice} onChange={e=>setMinPrice(e.target.value)}/>
                  <input aria-label="Maximum price" type="number" min="0" placeholder="Max price ₹" className="field !mt-0" value={maxPrice} onChange={e=>setMaxPrice(e.target.value)}/>
                </div>
              </div>
              {eventsLoading ? <LoadingState text="Loading events…"/> : upcoming.length === 0 ? <EmptyState title="No events found" text="Try a different search or check back soon."/> :
                <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">{upcoming.map((event, index) => {
                  const gradients = ['from-violet-600 to-indigo-900','from-rose-500 to-orange-700','from-cyan-600 to-blue-900']
                  const soldOut = event.available_seats <= 0
                  return <article key={event.id} className="overflow-hidden rounded-2xl bg-white shadow-card transition hover:-translate-y-1 hover:shadow-soft">
                    <div className={`relative flex h-40 items-end bg-gradient-to-br ${gradients[index%3]} p-5 text-white`}><span className="absolute right-5 top-5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold uppercase tracking-wider backdrop-blur">{event.category}</span><div><p className="text-xs font-semibold uppercase tracking-widest text-white/70">{event.event_code}</p><h3 className="mt-1 text-2xl font-black">{event.name}</h3></div></div>
                    <div className="p-5"><div className="space-y-3 text-sm text-slate-500"><p className="flex items-center gap-2"><CalendarDays size={16} className="text-accent"/>{prettyDate(event.event_datetime)}</p><p className="flex items-center gap-2"><MapPin size={16} className="text-accent"/>{event.venue}</p><p className="flex items-center gap-2"><Armchair size={16} className="text-accent"/>{event.available_seats} seats available</p></div>
                      <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4"><div><p className="text-xs text-slate-400">Ticket price</p><p className="text-xl font-black">{money(event.ticket_price)}</p></div>{user?.role !== 'admin' && <div className="flex items-center gap-2"><input aria-label="Ticket quantity" className="w-14 rounded-lg border border-slate-200 p-2 text-center text-sm" type="number" min="1" max={event.available_seats} disabled={soldOut} value={bookingQty[event.id] || 1} onChange={e=>setBookingQty({...bookingQty,[event.id]:e.target.value})}/><button disabled={soldOut || new Date(event.event_datetime) <= new Date()} onClick={()=>startBooking(event)} className="btn-primary disabled:cursor-not-allowed disabled:opacity-40">{soldOut ? 'Sold out' : 'Book'}</button></div>}</div>
                    </div>
                  </article>
                })}</div>}
            </section>
          </>
        )}
      </main>

      <footer className="border-t border-black/5 bg-white py-8"><div className="mx-auto flex max-w-7xl flex-col justify-between gap-3 px-5 text-xs text-slate-400 sm:flex-row"><span>© 2026 Evently. Built for experiences worth remembering.</span><span>{user?.role === 'admin' ? 'Discover · Manage · Experience' : 'Discover · Book · Experience'}</span></div></footer>

      {showCreate && user?.role === 'admin' && <div className="fixed inset-0 z-50 grid place-items-center bg-ink/60 p-4"><form onSubmit={createEvent} className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-2xl bg-white p-6 shadow-soft"><div className="mb-5 flex items-center justify-between"><div><p className="eyebrow">ADMIN WORKSPACE</p><h2 className="text-2xl font-black">{editingId ? 'Update event' : 'Create an event'}</h2></div><button type="button" aria-label="Close event form" onClick={()=>{setShowCreate(false);setEditingId(null)}}><X/></button></div><div className="grid gap-3 sm:grid-cols-2">{[['event_code','Event code'],['name','Event name'],['venue','Venue'],['category','Category'],['event_datetime','Date and time'],['ticket_price','Ticket price'],['available_seats','Available seats']].map(([key,label])=><label key={key} className="field-label">{label}{key === 'category' ? <select className="field" required value={eventForm.category} onChange={e=>setEventForm({...eventForm,category:e.target.value})}><option value="" disabled>Select a category</option>{categories.map(value=><option key={value} value={value}>{value}</option>)}</select> : <input className="field" required max={key==='ticket_price'?'9999999999.99':key==='available_seats'?'2147483647':undefined} minLength={['event_code','name','venue'].includes(key)?2:undefined} disabled={key==='available_seats' && !!editingId} min={key==='ticket_price'?'0':key==='available_seats'?'1':key==='event_code'||key==='name'||key==='venue'?'2':key==='event_datetime'?localDateTimeValue(new Date(Date.now()+60000).toISOString()).replace('T','T'):undefined} step={key==='ticket_price'?'0.01':key==='available_seats'?'1':undefined} type={key==='event_datetime'?'datetime-local':key==='ticket_price'||key==='available_seats'?'number':'text'} value={eventForm[key]} onChange={e=>setEventForm({...eventForm,[key]:e.target.value})}/>}</label>)}</div>{error && <p role="alert" className="mt-3 text-red-700">{error}</p>}<button className="btn-primary mt-6 w-full justify-center">{editingId ? 'Save changes' : 'Create event'}</button></form></div>}
      {bookingConfirm && <div className="fixed inset-0 z-50 grid place-items-center bg-ink/60 p-4"><section role="dialog" aria-modal="true" aria-labelledby="booking-confirm-title" className="w-full max-w-md rounded-2xl bg-white p-6 shadow-soft"><p className="eyebrow">CONFIRM YOUR BOOKING</p><h2 id="booking-confirm-title" className="mt-2 text-2xl font-black">{bookingConfirm.event.name}</h2><dl className="mt-5 space-y-3 text-sm"><div className="flex justify-between gap-4"><dt className="text-slate-500">Ticket price</dt><dd className="font-semibold">{money(bookingConfirm.event.ticket_price)}</dd></div><div className="flex justify-between gap-4"><dt className="text-slate-500">Number of tickets</dt><dd className="font-semibold">{bookingConfirm.tickets}</dd></div><div className="flex justify-between gap-4 border-t border-slate-100 pt-3 text-base"><dt className="font-bold">Total amount</dt><dd className="font-black">{money(bookingConfirm.event.ticket_price * bookingConfirm.tickets)}</dd></div></dl>{bookingError && <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{bookingError}</p>}<p className="mt-5 text-sm text-slate-600">Confirm this booking?</p><div className="mt-5 flex justify-end gap-3"><button type="button" disabled={bookingSubmitting} onClick={()=>setBookingConfirm(null)} className="btn-secondary">Cancel</button><button type="button" disabled={bookingSubmitting} onClick={confirmBooking} className="btn-primary disabled:opacity-50">{bookingSubmitting ? 'Booking…' : 'Confirm booking'}</button></div></section></div>}
    </div>
  )
}

function EmptyState({title,text}) {
  return <div className="mt-8 rounded-2xl border border-dashed border-slate-300 bg-white/60 px-6 py-16 text-center"><div className="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-violet-50 text-accent"><Ticket/></div><h3 className="mt-4 text-lg font-bold">{title}</h3><p className="mt-1 text-sm text-slate-500">{text}</p></div>
}

function LoadingState({text}) {
  return <div className="mt-8 rounded-2xl bg-white px-6 py-16 text-center text-sm text-slate-500" role="status">{text}</div>
}

export default App
