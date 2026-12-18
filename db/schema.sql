--
-- PostgreSQL database dump
--

\restrict lSwFjp6KmvtMXQNP0vjXAtW6wnMEQrR8TpuaJc36mEKb6FHC6KjcLTeQCbYr5OF

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA public;


--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON SCHEMA public IS 'standard public schema';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: backtest_runs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.backtest_runs (
    backtest_id bigint NOT NULL,
    symbol character varying(20) NOT NULL,
    strategy character varying(50) NOT NULL,
    configuration jsonb NOT NULL,
    initial_capital numeric(18,2) NOT NULL,
    final_equity numeric(18,2) NOT NULL,
    net_profit numeric(18,2) NOT NULL,
    return_pct numeric(12,6) NOT NULL,
    benchmark_return numeric(12,6) NOT NULL,
    total_executions integer NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: backtest_runs_backtest_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.backtest_runs ALTER COLUMN backtest_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.backtest_runs_backtest_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: backtest_trades; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.backtest_trades (
    trade_id bigint NOT NULL,
    backtest_id bigint NOT NULL,
    symbol character varying(20) NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    side character varying(4) NOT NULL,
    quantity integer NOT NULL,
    fill_price numeric(18,6) NOT NULL,
    commission numeric(18,6) NOT NULL,
    CONSTRAINT backtest_trades_commission_check CHECK ((commission >= (0)::numeric)),
    CONSTRAINT backtest_trades_fill_price_check CHECK ((fill_price > (0)::numeric)),
    CONSTRAINT backtest_trades_quantity_check CHECK ((quantity > 0)),
    CONSTRAINT backtest_trades_side_check CHECK (((side)::text = ANY ((ARRAY['BUY'::character varying, 'SELL'::character varying])::text[])))
);


--
-- Name: backtest_trades_trade_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.backtest_trades ALTER COLUMN trade_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.backtest_trades_trade_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: companies; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.companies (
    symbol character varying(20) NOT NULL,
    company_name text,
    exchange character varying(10) DEFAULT 'NSE'::character varying NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


--
-- Name: market_data; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.market_data (
    symbol character varying(20) NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    "interval" character varying(10) NOT NULL,
    open numeric NOT NULL,
    high numeric NOT NULL,
    low numeric NOT NULL,
    close numeric NOT NULL,
    volume bigint NOT NULL,
    CONSTRAINT market_data_check CHECK (((high >= open) AND (high >= close))),
    CONSTRAINT market_data_check1 CHECK (((low <= open) AND (low <= close))),
    CONSTRAINT market_data_close_check CHECK ((close > (0)::numeric)),
    CONSTRAINT market_data_high_check CHECK ((high > (0)::numeric)),
    CONSTRAINT market_data_low_check CHECK ((low > (0)::numeric)),
    CONSTRAINT market_data_open_check CHECK ((open > (0)::numeric)),
    CONSTRAINT market_data_volume_check CHECK ((volume >= 0))
);


--
-- Name: orders; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.orders (
    symbol character varying(20) NOT NULL,
    company_name character varying(100),
    price numeric(10,2)
);


--
-- Name: backtest_runs backtest_runs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.backtest_runs
    ADD CONSTRAINT backtest_runs_pkey PRIMARY KEY (backtest_id);


--
-- Name: backtest_trades backtest_trades_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.backtest_trades
    ADD CONSTRAINT backtest_trades_pkey PRIMARY KEY (trade_id);


--
-- Name: companies companies_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.companies
    ADD CONSTRAINT companies_pkey PRIMARY KEY (symbol);


--
-- Name: market_data market_data_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.market_data
    ADD CONSTRAINT market_data_pkey PRIMARY KEY (symbol, "timestamp", "interval");


--
-- Name: orders orders_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.orders
    ADD CONSTRAINT orders_pkey PRIMARY KEY (symbol);


--
-- Name: idx_backtest_trades_run; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_backtest_trades_run ON public.backtest_trades USING btree (backtest_id);


--
-- Name: idx_market_data_lookup; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_market_data_lookup ON public.market_data USING btree (symbol, "interval", "timestamp");


--
-- Name: backtest_runs backtest_runs_symbol_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.backtest_runs
    ADD CONSTRAINT backtest_runs_symbol_fkey FOREIGN KEY (symbol) REFERENCES public.companies(symbol);


--
-- Name: backtest_trades backtest_trades_backtest_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.backtest_trades
    ADD CONSTRAINT backtest_trades_backtest_id_fkey FOREIGN KEY (backtest_id) REFERENCES public.backtest_runs(backtest_id) ON DELETE CASCADE;


--
-- Name: backtest_trades backtest_trades_symbol_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.backtest_trades
    ADD CONSTRAINT backtest_trades_symbol_fkey FOREIGN KEY (symbol) REFERENCES public.companies(symbol);


--
-- Name: market_data market_data_symbol_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.market_data
    ADD CONSTRAINT market_data_symbol_fkey FOREIGN KEY (symbol) REFERENCES public.companies(symbol);


--
-- PostgreSQL database dump complete
--

\unrestrict lSwFjp6KmvtMXQNP0vjXAtW6wnMEQrR8TpuaJc36mEKb6FHC6KjcLTeQCbYr5OF

